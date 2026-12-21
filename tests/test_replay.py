import unittest
from ml.continual_learning.replay import Example,ReplayLearner,forgetting

class ReplayTests(unittest.TestCase):
    def test_labels_blocked_until_availability_and_unknowns_absent(self):
        learner=ReplayLearner(1);late=Example('a',[1.],1,4)
        with self.assertRaises(ValueError):learner.update(late,3)
        self.assertEqual(learner.updates,0)
        learner.update(late,4);self.assertEqual(learner.updates,1)
    def test_duplicates_and_invalid_labels_rejected(self):
        learner=ReplayLearner(1);item=Example('x',[1.],0,1);learner.update(item,1)
        with self.assertRaises(ValueError):learner.update(item,2)
        with self.assertRaises(ValueError):learner.update(Example('y',[1.],None,1),1)
    def test_replay_checkpoint_and_capacity(self):
        learner=ReplayLearner(1,replay_capacity=2)
        for i in range(3):learner.update(Example(str(i),[float(i)],[0,1,1][i],i),i)
        restored=ReplayLearner.restore(learner.checkpoint())
        self.assertEqual(len(restored.replay),2);self.assertEqual(restored.updates,3)
        cp=learner.checkpoint();cp['bias']=2
        with self.assertRaises(ValueError):ReplayLearner.restore(cp)
    def test_released_batch_and_forgetting(self):
        learner=ReplayLearner(1);examples=[Example('a',[1.],1,2),Example('b',[-1.],0,5)]
        self.assertEqual(learner.receive(examples,3,replay_count=1),1)
        self.assertEqual(learner.receive(examples,5,replay_count=1),1)
        result=forgetting(learner,learner,[{'features':[1.],'label':1},{'features':[-1.],'label':0}])
        self.assertEqual(result['forgetting'],0)

if __name__=='__main__':unittest.main()
