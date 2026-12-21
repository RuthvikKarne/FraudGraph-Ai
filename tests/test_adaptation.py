import unittest
from ml.adaptation.controller import Controller

class AdaptationTests(unittest.TestCase):
    def test_three_actions_and_evidence_gates(self):
        c=Controller(20)
        self.assertEqual(c.decide('n',0,0,None,0,2,10).action,'no_update')
        self.assertEqual(c.decide('p',0.3,0.1,0.2,3,2,10).action,'partial_update')
        self.assertEqual(c.decide('f',0.8,0.8,0.7,8,2,10).action,'full_retrain')
    def test_budget_reservation_exhaustion_and_settlement(self):
        c=Controller(3);c.decide('one',0.5,0,0.3,4,2,5)
        self.assertEqual(c.decide('two',0.5,0,0.3,4,2,5).action,'no_update')
        c.settle('one',1.5);self.assertEqual(c.spent,1.5)
    def test_duplicate_and_invalid_decisions_rejected(self):
        c=Controller(5);c.decide('x',0,0,None,0,1,3)
        with self.assertRaises(ValueError):c.decide('x',0,0,None,0,1,3)
        with self.assertRaises(ValueError):c.decide('y',0,0,0,0,1,3)
        with self.assertRaises(ValueError):c.settle('missing',1)

if __name__=='__main__':unittest.main()
