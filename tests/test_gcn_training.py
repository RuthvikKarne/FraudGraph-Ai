import tempfile
import unittest
from pathlib import Path

import numpy as np

try:
    import torch
    AVAILABLE = True
except ImportError:
    AVAILABLE = False

if AVAILABLE:
    from ml.datasets.pipeline import prepare, synthetic
    from ml.models.train_gcn import _snapshot, train


@unittest.skipUnless(AVAILABLE, 'Install requirements-gnn.txt for trainable GCN tests')
class GcnTrainingTests(unittest.TestCase):
    def test_snapshot_excludes_future_nodes_and_edges(self):
        rows, edges = synthetic()
        visible, ids, adjacency, features = _snapshot(rows, edges, 2)
        self.assertEqual(len(visible), 20)
        self.assertTrue(all(row['step'] <= 2 for row in visible))
        self.assertEqual(tuple(adjacency.shape), (20, 20))
        self.assertEqual(tuple(features.shape), (20, 3))
        self.assertEqual(len(ids), 20)

    def test_training_is_reproducible_and_writes_real_predictions(self):
        with tempfile.TemporaryDirectory() as root:
            base = Path(root)
            rows, edges = synthetic()
            prepare(rows, edges, base / 'data', 'synthetic', {})
            first = train(base / 'data', base / 'first', seed=3, epochs=3, hidden=4)
            second = train(base / 'data', base / 'second', seed=3, epochs=3, hidden=4)
            self.assertEqual(first['training_support'], second['training_support'])
            self.assertEqual(first['test'], second['test'])
            predictions = __import__('json').loads((base / 'first' / 'test_predictions.json').read_text())
            self.assertTrue(predictions)
            self.assertTrue(all(0 <= row['probability'] <= 1 for row in predictions))
            self.assertTrue((base / 'first' / 'gcn.pt').is_file())


if __name__ == '__main__':
    unittest.main()
