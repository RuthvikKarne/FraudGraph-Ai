import unittest
from ml.datasets.pipeline import synthetic
from ml.models.temporal import TemporalState,resume

class TemporalTests(unittest.TestCase):
    def test_predict_before_label_release_and_never_use_future_edges(self):
        rows,edges=synthetic();seen=[];state=TemporalState('synthetic','m1')
        out=state.predict_step(1,rows,edges,lambda row,visible,links:(seen.append((len(visible),len(links))) or 0.2))
        self.assertEqual(len(out),10);self.assertEqual(seen[0],(10,9))
        self.assertEqual(state.release_labels(1,rows),[])
        labels=state.release_labels(4,rows)
        self.assertTrue(all(x['available_step']<=4 for x in labels))
    def test_strict_step_order_and_version(self):
        rows,edges=synthetic();state=TemporalState('synthetic','m1')
        state.predict_step(1,rows,edges,lambda *_:0.4)
        with self.assertRaises(ValueError):state.predict_step(1,rows,edges,lambda *_:0.4)
        with self.assertRaises(ValueError):state.predict_step(2,rows,edges,lambda *_:1.4)
        with self.assertRaises(ValueError):resume(state.checkpoint(),'synthetic','m2')
    def test_checkpoint_roundtrip_integrity(self):
        rows,edges=synthetic();state=TemporalState('synthetic','m1')
        state.predict_step(1,rows,edges,lambda *_:0.4)
        other=resume(state.checkpoint(),'synthetic','m1')
        self.assertEqual(other.predictions,state.predictions)
        cp=state.checkpoint();cp['last_step']=20
        with self.assertRaises(ValueError):resume(cp,'synthetic','m1')

if __name__=='__main__':unittest.main()
