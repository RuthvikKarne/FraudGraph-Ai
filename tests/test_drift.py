import unittest
from ml.drift.monitor import ADWIN,PageHinkley,psi,feature_shift,prediction_shift,verified_error_event

class DriftTests(unittest.TestCase):
    def test_psi_and_unlabeled_signals_are_not_concept_drift(self):
        event=feature_shift([[0.0],[0.1],[0.2],[0.3]],[[10.],[11.],[12.],[13.]])
        self.assertEqual(event.signal_kind,'covariate');self.assertFalse(event.concept_drift_confirmed)
        pred=prediction_shift([0.1,0.2,0.3],[0.8,0.9,0.95])
        self.assertEqual(pred.signal_kind,'prediction_shift');self.assertFalse(pred.concept_drift_confirmed)
    def test_verified_degradation_requires_labels(self):
        event=verified_error_event([(4,0),(5,1),(6,1),(7,1)])
        self.assertTrue(event.concept_drift_confirmed);self.assertEqual(event.verified_label_count,4)
        self.assertEqual(event.evidence['error_count'],3)
    def test_adwin_controlled_step_change(self):
        detector=ADWIN(delta=0.05,min_window=5)
        for _ in range(30):self.assertFalse(detector.update(0.0))
        found=any(detector.update(1.0) for _ in range(30))
        self.assertTrue(found)
    def test_page_hinkley_controlled_increase_and_invalids(self):
        detector=PageHinkley(delta=0,threshold=1.0,alpha=1.0)
        for _ in range(10):detector.update(0.0)
        self.assertTrue(any(detector.update(1.0) for _ in range(6)))
        with self.assertRaises(ValueError):psi([], [1])
        with self.assertRaises(ValueError):detector.update(2)

if __name__=='__main__':unittest.main()
