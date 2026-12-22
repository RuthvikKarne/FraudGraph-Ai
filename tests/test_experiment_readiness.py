import unittest
from scripts.experiment_readiness import EXPERIMENTS, inspect, render


class ExperimentReadinessTests(unittest.TestCase):
    def test_all_prespecified_studies_are_reported_without_metrics(self):
        report = inspect()
        self.assertEqual([x['id'] for x in report['experiments']], list('ABCDEFGHI'))
        self.assertTrue(all(x['status'] == 'blocked' for x in report['experiments']))
        self.assertEqual(report['report_type'], 'input_readiness_only_no_experiment_results')
        self.assertTrue(report['path_presence']['synthetic_smoke_artifacts'])
        self.assertTrue(report['path_presence']['raw_benchmark_data'])
        self.assertTrue(report['path_presence']['model_artifacts'])
        self.assertTrue(report['path_presence']['graph_model_artifacts'])
        self.assertTrue(all(item['status'] == 'blocked' for item in report['experiments']))
        self.assertNotIn('AP:', render(report))

    def test_report_states_input_gates(self):
        report = inspect()
        text = render(report)
        self.assertIn('No experiment was run', text)
        self.assertIn('adjudicated question/evidence set', text)
        self.assertIn('human-scored outputs', text)


if __name__ == '__main__': unittest.main()
