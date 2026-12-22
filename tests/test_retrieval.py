import unittest
from genai.retrieval.evaluate import rank,measure

class RetrievalTests(unittest.TestCase):
    def test_metrics_known_rankings(self):
        m=measure(['a','x','b'],{'a','b'},2)
        self.assertEqual(m['precision_at_k'],0.5);self.assertEqual(m['recall_at_k'],0.5)
        self.assertAlmostEqual(m['mrr'],1);self.assertGreater(m['ndcg_at_k'],0.6)
    def test_modes_are_deterministic_and_distinct(self):
        docs={'a':'account transfer cashout','b':'device login records','c':'account transfer timeline'}
        edges={('a','b')}
        v=rank('account transfer',docs,'vector',edges,{'a'})
        h=rank('account transfer',docs,'hybrid',edges,{'a'})
        g=rank('device',docs,'graph',edges,{'a'})
        self.assertEqual(v,rank('account transfer',docs,'vector',edges,{'a'}))
        self.assertEqual(g[0],'b');self.assertNotEqual(g,v)
    def test_invalid_arguments(self):
        with self.assertRaises(ValueError):measure([],set(),0)
        with self.assertRaises(ValueError):rank('x',{},'bad',set(),set())

if __name__=='__main__':unittest.main()
