"""Requires requirements-baselines.txt; tests actual model behavior."""
import tempfile
import unittest
from pathlib import Path
import importlib.util

AVAILABLE = all(importlib.util.find_spec(m) for m in ['sklearn','xgboost','joblib'])
if AVAILABLE:
    from ml.baselines.train import eligible, metrics, threshold_for, train, load_data
    from ml.datasets.pipeline import synthetic, prepare

@unittest.skipUnless(AVAILABLE, 'Install requirements-baselines.txt to run ML tests')
class BaselineTests(unittest.TestCase):
    def test_availability_and_unknown_mask(self):
        rows,_ = synthetic()
        selected = eligible(rows,29)
        self.assertTrue(all(r['step'] <=26 and r['label'] is not None for r in selected))

    def test_metrics_and_threshold(self):
        result=metrics([0,0,1,1],[0.1,0.2,0.8,0.9],0.5)
        self.assertEqual(result['confusion_matrix'],[[2,0],[0,2]])
        self.assertEqual(result['average_precision'],1)
        self.assertIsNone(metrics([0,0],[0.1,0.2],0.5)['roc_auc'])
        self.assertEqual(threshold_for([0,0],[0.1,0.2])[0],0.5)

    def test_training_serialization_and_reproducibility(self):
        with tempfile.TemporaryDirectory() as root:
            p=Path(root)
            rows,edges=synthetic()
            prepare(rows,edges,p/'data','synthetic',{})
            a=train(p/'data',p/'a')
            b=train(p/'data',p/'b')
            self.assertEqual(set(a['models']),{'logistic_regression','random_forest','xgboost'})
            for name in a['models']:
                self.assertEqual(a['models'][name]['test'], b['models'][name]['test'])
                self.assertEqual(a['models'][name]['threshold'],b['models'][name]['threshold'])
            with self.assertRaises(ValueError): train(p/'data',p/'a')
            (p/'data'/'test.json').write_text('[]')
            with self.assertRaises(ValueError): load_data(p/'data')
