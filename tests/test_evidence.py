import unittest
from genai.ingestion.evidence import Evidence,EvidenceStore

class EvidenceTests(unittest.TestCase):
    def test_immutable_versions_and_scoped_retrieval(self):
        store=EvidenceStore();a=Evidence('a','v1','w','case1','note','transfer linked account',1)
        store.add(a);store.add(a)
        store.add(Evidence('a','v2','w','case1','note','new transfer note',2))
        store.add(Evidence('b','v1','w','case2','note','transfer linked account',1))
        self.assertEqual(len(store.retrieve(['transfer'],'w','case1')),2)
        self.assertEqual(store.retrieve(['transfer'],'w','case2')[0].evidence_id,'b')
        with self.assertRaises(ValueError):store.add(Evidence('a','v1','w','case1','note','tampered',1))
    def test_graph_traversal_filters_access(self):
        s=EvidenceStore()
        for e in [Evidence('a','v1','w','c','tx','a'),Evidence('b','v1','w','c','tx','b'),Evidence('secret','v1','w','other','tx','secret')]:s.add(e)
        s.relate('a','b','FLOWS_TO');s.relate('b','secret','FLOWS_TO')
        self.assertEqual({x.evidence_id for x in s.neighborhood('a','w','c',2)},{'a','b'})
        self.assertEqual(s.neighborhood('missing','w','c'),[])
    def test_bounds_and_relation_allowlist(self):
        s=EvidenceStore();s.add(Evidence('a','v1','w','c','tx','x'))
        with self.assertRaises(ValueError):s.neighborhood('a','w','c',3)
        with self.assertRaises(ValueError):s.relate('a','a','DELETE')

if __name__=='__main__':unittest.main()
