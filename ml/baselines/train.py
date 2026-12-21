"""Train frozen CPU baselines and record honest synthetic/benchmark results."""
from __future__ import annotations
import argparse
import importlib.metadata
import json
import platform
import subprocess
import time
from pathlib import Path
import joblib
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (average_precision_score, roc_auc_score, precision_recall_curve,
                             auc, confusion_matrix, precision_score, recall_score, f1_score,
                             fbeta_score, brier_score_loss)
from sklearn.calibration import CalibratedClassifierCV
from sklearn.frozen import FrozenEstimator
from xgboost import XGBClassifier
from ml.datasets.pipeline import digest

def eligible(rows: list[dict], cutoff: int) -> list[dict]:
    return [r for r in rows if r['label'] is not None and
            max(r['step'], r['observed_step'], r['label_available_step']) <= cutoff]

def metrics(y, probability, threshold: float) -> dict:
    y, probability = np.asarray(y), np.asarray(probability)
    if not len(y):
        return {'support': 0, 'undefined_reason': 'no available labeled rows'}
    predicted = probability >= threshold
    tn, fp, fn, tp = confusion_matrix(y, predicted, labels=[0, 1]).ravel()
    both = len(np.unique(y)) == 2
    precision, recall, _ = precision_recall_curve(y, probability) if both else ([], [], [])
    return {'support': len(y), 'positive_support': int(sum(y)),
            'precision': float(precision_score(y, predicted, zero_division=0)),
            'recall': float(recall_score(y, predicted, zero_division=0)),
            'f1': float(f1_score(y, predicted, zero_division=0)),
            'f2': float(fbeta_score(y, predicted, beta=2, zero_division=0)),
            'average_precision': float(average_precision_score(y, probability)) if both else None,
            'pr_auc_trapezoidal': float(auc(recall, precision)) if both else None,
            'roc_auc': float(roc_auc_score(y, probability)) if both else None,
            'ranking_undefined_reason': None if both else 'single class',
            'false_positive_rate': float(fp / (fp + tn)) if fp + tn else None,
            'confusion_matrix': [[int(tn), int(fp)], [int(fn), int(tp)]],
            'brier_score': float(brier_score_loss(y, probability))}

def threshold_for(y, probability) -> tuple[float, str]:
    if len(set(y)) < 2:
        return 0.5, 'fallback: validation has fewer than two classes'
    candidates = sorted(set([0.0, 0.5, 1.0] + list(map(float, probability))))
    # Highest threshold wins ties, reducing alerts when F2 is equal.
    best = max(candidates, key=lambda t: (fbeta_score(y, np.asarray(probability) >= t, beta=2, zero_division=0), t))
    return best, 'maximum validation F2; highest-threshold tie break'

def load_data(folder: Path) -> tuple[dict, dict]:
    manifest = json.loads((folder / 'manifest.json').read_text())
    required = {'train.json', 'validation.json', 'test.json', 'transform.json', 'edges.json'}
    if not required <= set(manifest['files']):
        raise ValueError('Incomplete manifest')
    for name in required:
        if digest(folder / name) != manifest['files'][name]:
            raise ValueError('Dataset integrity mismatch: ' + name)
    data = {name: json.loads((folder / (name + '.json')).read_text()) for name in ('train', 'validation', 'test')}
    bounds = {'train': (1, 29), 'validation': (30, 34), 'test': (35, 49)}
    seen = set()
    for name, rows in data.items():
        for row in rows:
            if row['id'] in seen or not bounds[name][0] <= row['step'] <= bounds[name][1]:
                raise ValueError('Duplicate identity or chronological split violation')
            seen.add(row['id'])
            if len(row['features']) != manifest['feature_width'] or not all(np.isfinite(row['features'])):
                raise ValueError('Invalid feature vector')
    return manifest, data

def train(folder: Path, output: Path, seed: int = 17) -> dict:
    manifest, data = load_data(folder)
    if output.exists():
        raise ValueError('Use a new run directory')
    # Base model fit at step 29; separate held-out historical calibration.
    base = eligible([r for r in data['train'] if r['step'] <= 20], 29)
    calibration = eligible([r for r in data['train'] if r['step'] > 20], 29)
    validation = eligible(data['validation'], 34)
    test = eligible(data['test'], 52)  # Drain delayed labels only for scoring frozen predictions.
    if len({r['label'] for r in base}) != 2:
        raise ValueError('Base training requires both classes')
    if not validation or not test:
        raise ValueError('Validation and test need available labels')
    def xy(rows):
        return np.asarray([r['features'] for r in rows], dtype=float), np.asarray([r['label'] for r in rows], dtype=int)
    x, y = xy(base)
    xc, yc = xy(calibration)
    xv, yv = xy(validation)
    xt, yt = xy(test)
    ratio = float(sum(y == 0) / sum(y == 1))
    models = {'logistic_regression': LogisticRegression(C=1.0, class_weight='balanced', max_iter=1000, random_state=seed),
              'random_forest': RandomForestClassifier(n_estimators=100, max_depth=6, min_samples_leaf=2, class_weight='balanced', n_jobs=1, random_state=seed),
              'xgboost': XGBClassifier(n_estimators=100, max_depth=3, learning_rate=0.05, subsample=1.0, colsample_bytree=1.0, scale_pos_weight=ratio, n_jobs=1, tree_method='hist', random_state=seed, eval_metric='logloss')}
    output.mkdir(parents=True)
    report = {'dataset_kind': manifest['kind'], 'synthetic': manifest['synthetic'], 'seed': seed,
              'dataset_manifest_sha256': digest(folder / 'manifest.json'),
              'code_sha': subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip(),
              'training_source_sha256': digest(Path(__file__)),
              'python': platform.python_version(), 'platform': platform.platform(),
              'versions': {name: importlib.metadata.version(name) for name in ['numpy','scipy','scikit-learn','xgboost','joblib','threadpoolctl']},
              'counts': {'base':len(base),'calibration':len(calibration),'validation':len(validation),'test':len(test)},
              'protocol': 'base <=20; calibration 21-26; label availability <=29; threshold labels <=34; test labels drained to52',
              'models': {}}
    for name, model in models.items():
        start = time.perf_counter()
        model.fit(x,y)
        calibration_status = 'not fitted: insufficient calibration classes'
        fitted = model
        if len(set(yc)) == 2:
            fitted = CalibratedClassifierCV(FrozenEstimator(model), method='sigmoid')
            fitted.fit(xc,yc)
            calibration_status = 'sigmoid on held-out historical rows'
        training_seconds = time.perf_counter() - start
        threshold, reason = threshold_for(yv, fitted.predict_proba(xv)[:,1])
        fitted.predict_proba(xt)  # Warm-up excluded from measurement.
        start = time.perf_counter()
        probability = fitted.predict_proba(xt)[:,1]
        batch_seconds = time.perf_counter() - start
        artifact = output / (name + '.joblib')
        joblib.dump({'model':fitted, 'threshold':threshold, 'transform':json.loads((folder/'transform.json').read_text()), 'feature_width':manifest['feature_width']}, artifact)
        # Only deserialize artifacts created by this process; never accept untrusted pickle.
        restored = joblib.load(artifact)
        if not np.allclose(probability, restored['model'].predict_proba(xt)[:,1], atol=1e-12):
            raise RuntimeError('Serialization round-trip changed predictions')
        parameters = {k: ('NaN' if isinstance(v,float) and np.isnan(v) else v) for k,v in model.get_params().items()}
        report['models'][name] = {'parameters': parameters, 'calibration':calibration_status,
            'threshold':threshold, 'threshold_reason':reason, 'training_seconds':training_seconds,
            'inference_batch_seconds':batch_seconds, 'inference_seconds_per_row':batch_seconds/len(test),
            'artifact_sha256':digest(artifact), 'validation':metrics(yv,fitted.predict_proba(xv)[:,1],threshold),
            'test':metrics(yt,probability,threshold)}
        (output/(name+'_predictions.json')).write_text(json.dumps([{'id':r['id'],'step':r['step'],'label_available_step':r['label_available_step'],'label':int(label),'probability':float(p)} for r,label,p in zip(test,yt,probability)], indent=2)+'\n')
    (output/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    lines = ['# Baseline run', '', 'SYNTHETIC SMOKE TEST — not financial benchmark evidence.' if manifest['synthetic'] else 'Benchmark run; inspect dataset license and provenance.', '', '| Model | AP | F2 | ROC-AUC | Training seconds |', '| --- | --- | --- | --- | --- |']
    for name, r in report['models'].items():
        lines.append(f"| {name} | {r['test']['average_precision']} | {r['test']['f2']} | {r['test']['roc_auc']} | {r['training_seconds']:.6f} |")
    (output/'report.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    return report

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--seed', type=int, default=17)
    args = parser.parse_args()
    result = train(args.data,args.output,args.seed)
    print(json.dumps({k:v['test'] for k,v in result['models'].items()},indent=2))
