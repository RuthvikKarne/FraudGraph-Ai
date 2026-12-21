import unittest
from ml.datasets.pipeline import synthetic
from ml.graphs.build import build_graph, validate, statistics

class GraphTests(unittest.TestCase):
    def test_cutoff_masks_nodes_labels_and_edges(self):
        rows,edges=synthetic(); g=build_graph(rows,edges,'synthetic',4); validate(g)
        self.assertTrue(all(n['step']<=4 and n['observed_step']<=4 for n in g['nodes']))
        by_id={n['id']:n for n in g['nodes']}
        self.assertTrue(all(by_id[r['id']]['label'] is None or r['label_available_step']<=4 for r in rows if r['step']<=4))
        self.assertTrue(all(e['available_step']<=4 for e in g['edges']))
    def test_direction_and_temporal_edge_availability(self):
        rows=[{'id':'demo:tx:a','step':1,'observed_step':1,'label_available_step':1,'label':None,'features':[1]}, {'id':'demo:tx:b','step':3,'observed_step':3,'label_available_step':3,'label':1,'features':[2]}]
        g=build_graph(rows,[('demo:tx:a','demo:tx:b')],'demo',3)
        self.assertEqual(g['edges'][0]['available_step'],3)
        self.assertEqual(g['edges'][0]['source'],'demo:tx:a')
        self.assertEqual(len(build_graph(rows,[('demo:tx:a','demo:tx:b')],'demo',2)['edges']),0)
    def test_isolation_duplicates_self_loops_and_dangling_rejected(self):
        rows,_=synthetic()
        with self.assertRaises(ValueError): build_graph(rows,[],'other',49)
        with self.assertRaises(ValueError): build_graph(rows,[(rows[0]['id'],rows[0]['id'])],'synthetic',49)
        with self.assertRaises(ValueError): build_graph(rows,[(rows[0]['id'],rows[1]['id'])]*2,'synthetic',49)
        g=build_graph(rows,[], 'synthetic',49);g['edges']=[{'source':'missing','target':rows[0]['id'],'kind':'FLOWS_TO','available_step':1}]
        with self.assertRaises(ValueError): validate(g)
    def test_statistics_are_grounded_in_graph(self):
        rows,edges=synthetic();g=build_graph(rows,edges,'synthetic',2);s=statistics(g)
        self.assertEqual(s['nodes'],20);self.assertEqual(s['directed_edges'],19)

if __name__=='__main__':unittest.main()
