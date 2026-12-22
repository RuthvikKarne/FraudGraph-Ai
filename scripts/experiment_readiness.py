"""Inspect required local inputs for the prespecified Phase 18 experiments."""
from __future__ import annotations
import importlib.util
import json
from pathlib import Path
import platform
import sys

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENTS = {
    'A': ('Tabular/static/temporal model comparison', ['real benchmark data', 'scikit-learn', 'XGBoost', 'PyTorch', 'PyTorch Geometric']),
    'B': ('Update policy and detection/cost frontier', ['trained baseline and graph models', 'chronological stream artifacts']),
    'C': ('Label delay and forgetting sweep', ['trained model predictions', 'chronological released-label stream']),
    'D': ('Matched compute and latency comparison', ['runnable model variants', 'declared benchmark hardware and repeated runs']),
    'E': ('Explanation fidelity and stability', ['trained model and prediction artifacts', 'held-out explanation evaluation set']),
    'F': ('Retrieval quality against human gold evidence', ['case-separated adjudicated question/evidence set', 'persistent or benchmark retrieval corpus']),
    'G': ('Provider generation quality and cost', ['configured provider', 'reviewed prompts and human-scored outputs']),
    'H': ('Assistant workflow comparison', ['configured provider and controlled workflow runtime', 'human-scored task set']),
    'I': ('Component ablations', ['completed runnable base pipeline', 'paired experiment artifacts for each ablation']),
}


def inspect() -> dict:
    modules = {name: importlib.util.find_spec(name) is not None for name in
               ('sklearn', 'xgboost', 'torch', 'torch_geometric')}
    artifact_reports = list((ROOT / 'artifacts').glob('**/report.json')) if (ROOT / 'artifacts').exists() else []
    eligible_artifacts = False
    synthetic_artifacts = False
    for report_path in artifact_reports:
        try:
            synthetic = json.loads(report_path.read_text(encoding='utf-8')).get('synthetic') is True
            synthetic_artifacts |= synthetic
            eligible_artifacts |= not synthetic
        except (OSError, json.JSONDecodeError):
            continue
    elliptic_files = ROOT / 'data' / 'raw' / 'elliptic'
    gcn_reports = list((ROOT / 'artifacts').glob('**/report.json')) if (ROOT / 'artifacts').exists() else []
    trained_gcn = any('GCN' in json.loads(path.read_text(encoding='utf-8')).get('architecture', '')
                      and json.loads(path.read_text(encoding='utf-8')).get('dataset_kind') == 'elliptic'
                      for path in gcn_reports if path.is_file())
    paths = {'raw_benchmark_data': all((elliptic_files / name).is_file() for name in
                                       ('elliptic_txs_features.csv', 'elliptic_txs_classes.csv', 'elliptic_txs_edgelist.csv')),
             'model_artifacts': eligible_artifacts,
             'graph_model_artifacts': trained_gcn,
             'model_variant_artifacts': False,
             'uncertainty_artifacts': False,
             'adaptation_artifacts': False,
             'delay_sweep_artifacts': False,
             'explanation_evaluation_artifacts': False,
             'ablation_artifacts': False,
             'synthetic_smoke_artifacts': synthetic_artifacts,
             'adjudicated_retrieval_set': (ROOT / 'data' / 'retrieval_gold.json').exists()}
    blocked = {
        'A': not paths['raw_benchmark_data'] or not all(modules.values()),
        'B': not paths['model_artifacts'] or not paths['graph_model_artifacts'] or not paths['adaptation_artifacts'],
        'C': not paths['model_artifacts'] or not paths['graph_model_artifacts'] or not paths['delay_sweep_artifacts'],
        'D': not paths['graph_model_artifacts'] or not paths['model_variant_artifacts'] or not paths['uncertainty_artifacts'],
        'E': not paths['graph_model_artifacts'] or not paths['explanation_evaluation_artifacts'],
        'F': not paths['adjudicated_retrieval_set'], 'G': True, 'H': True,
        'I': not paths['graph_model_artifacts'] or not paths['ablation_artifacts'],
    }
    experiments = [{'id': key, 'name': name, 'prerequisites': requirements,
                    'status': 'blocked' if blocked[key] else 'inputs_present_requires_protocol_review'}
                   for key, (name, requirements) in EXPERIMENTS.items()]
    return {'report_type': 'input_readiness_only_no_experiment_results',
            'python': sys.version.split()[0], 'platform': platform.platform(),
            'module_available': modules, 'path_presence': paths, 'experiments': experiments}


def render(report: dict) -> str:
    lines = ['# Phase 18 experiment readiness', '',
             '**Input audit only. No experiment was run and no metrics were produced.**', '',
             f"Python: `{report['python']}`; platform: `{report['platform']}`.", '',
             '| ID | Prespecified experiment | Status | Prerequisites |', '|---|---|---|---|']
    for item in report['experiments']:
        lines.append(f"| {item['id']} | {item['name']} | {item['status']} | {', '.join(item['prerequisites'])} |")
    lines += ['', 'Observed package availability: ' + ', '.join(f"`{k}`={'available' if v else 'missing'}" for k, v in report['module_available'].items()) + '.',
              'Observed path presence: ' + ', '.join(f"`{k}`={'present' if v else 'absent'}" for k, v in report['path_presence'].items()) + '.',
              '', 'A readiness status is not scientific validation. Re-run this script after inputs are supplied; execute the registered protocol with immutable manifests, paired seeds, uncertainty estimates, and programmatic tables before reporting results.', '']
    return '\n'.join(lines)


if __name__ == '__main__':
    result = inspect()
    target = ROOT / 'docs'
    (target / 'experiment-readiness.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    (target / 'experiment-readiness.md').write_text(render(result), encoding='utf-8')
    print(f"Wrote input readiness only: {sum(x['status'] == 'blocked' for x in result['experiments'])}/9 blocked; no experiments run.")
