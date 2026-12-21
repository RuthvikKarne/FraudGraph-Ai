import unittest
import numpy as np
from ml.models.gnn import initialize,forward

class GnnReferenceTests(unittest.TestCase):
    def test_all_architectures_return_finite_node_scores(self):
        x=np.array([[1.,0.],[0.,1.],[1.,1.]])
        edges=np.array([[0,1],[1,2]])
        weights=initialize(17,2,4)
        for kind in ('gcn','graphsage','gat'):
            y=forward(kind,x,edges,weights)
            self.assertEqual(y.shape,(3,1));self.assertTrue(np.isfinite(y).all())
    def test_seeded_weights_repeat(self):
        a=initialize(9,2);b=initialize(9,2)
        self.assertTrue(all(np.array_equal(a[k],b[k]) for k in a))
    def test_rejects_invalid_shapes_edges_and_architecture(self):
        w=initialize(1,2)
        with self.assertRaises(ValueError):forward('gcn',[[1,2]],[[0,2]],w)
        with self.assertRaises(ValueError):forward('gat',[[float('nan'),1]],[],w)
        with self.assertRaises(ValueError):forward('other',[[1,2]],[],w)

if __name__=='__main__':unittest.main()
