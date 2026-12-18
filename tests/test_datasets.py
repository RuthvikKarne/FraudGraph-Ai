import copy
import csv
import tempfile
import unittest
from pathlib import Path
from ml.datasets.pipeline import synthetic, validate, observable, fit, prepare, elliptic

class DatasetTests(unittest.TestCase):
    def test_deterministic_and_immutable(self):
        with tempfile.TemporaryDirectory() as root:
            a, b = Path(root)/'a', Path(root)/'b'
            rows, edges = synthetic()
            self.assertEqual(prepare(rows, edges, a, 'synthetic', {}), prepare(rows, edges, b, 'synthetic', {}))
            self.assertEqual((a/'test.json').read_bytes(), (b/'test.json').read_bytes())
            with self.assertRaises(ValueError):
                prepare(rows, edges, a, 'synthetic', {})

    def test_future_labels_edges_and_nodes_hidden(self):
        rows, edges = synthetic()
        view, links = observable(rows, edges, 2)
        self.assertTrue(all(r['step'] <= 2 and r['label'] is None for r in view))
        ids = {r['id'] for r in view}
        self.assertTrue(all(a in ids and b in ids for a,b in links))
        self.assertEqual(len(view), 20)

    def test_test_values_do_not_change_transform(self):
        rows, _ = synthetic()
        baseline = fit(rows)
        for r in rows:
            if r['step'] > 29:
                r['features'] = [1e12]*3
        self.assertEqual(baseline, fit(rows))

    def test_duplicates_dangling_nonfinite_rejected(self):
        rows, edges = synthetic()
        for r,e in [(rows + [rows[0]], edges), (rows, edges + [edges[0]]), (rows, [('missing',rows[0]['id'])])]:
            with self.assertRaises(ValueError): validate(r,e)
        bad = copy.deepcopy(rows)
        bad[0]['features'][0] = float('nan')
        with self.assertRaises(ValueError): validate(bad,edges)

    def test_training_missing_imputation_and_unknown_labels(self):
        rows, _ = synthetic()
        rows[0]['features'][0] = None
        self.assertIsInstance(fit(rows)[0]['median'], float)
        self.assertIsNone(rows[0]['label'])

    def test_elliptic_fixture_schema_and_aggregate_exclusion(self):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            fixtures = {'elliptic_txs_classes.csv': [['txId','class'],['1','unknown'],['2','1']],
                        'elliptic_txs_features.csv': [['1',1]+[0]*93+[999]*72,['2',35]+[1]*93+[888]*72],
                        'elliptic_txs_edgelist.csv': [['txId1','txId2'],['1','2']]}
            for name, data in fixtures.items():
                with (folder/name).open('w',newline='') as f: csv.writer(f).writerows(data)
            rows, edges = elliptic(folder)
            validate(rows,edges)
            self.assertEqual(len(rows[0]['features']),93)
            self.assertIsNone(rows[0]['label'])
            self.assertEqual(rows[1]['label'],1)
            self.assertEqual(observable(rows,edges,29)[1],[])
