import unittest
from ml.explainability.linear import explain_linear,perturbation_fidelity

class ExplainTests(unittest.TestCase):
    def test_contributions_sum_to_model_logit_and_rank(self):
        e=explain_linear([2.,-1.],0.5,[3.,2.],['a','b'],2)
        self.assertAlmostEqual(e['logit'],4.5);self.assertEqual(e['features'][0]['feature'],'a')
    def test_perturbation_and_baseline_dependence(self):
        score=lambda x:1/(1+__import__('math').exp(-(x[0]*2+x[1]*-1+0.5)))
        e=explain_linear([2.,-1.],0.5,[3.,2.],['a','b'],2)
        result=perturbation_fidelity(score,[3.,2.],e,1)
        self.assertGreater(result['absolute_score_change'],0)
        other=explain_linear([2.,-1.],0.5,[3.,2.],['a','b'],2,[1.,1.])
        self.assertNotEqual(e['features'][0]['contribution'],other['features'][0]['contribution'])
    def test_rejects_invalid_contracts(self):
        with self.assertRaises(ValueError):explain_linear([1],0,[1,2],['x'])

if __name__=='__main__':unittest.main()
