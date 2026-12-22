"""Cross-module checks for the implemented, dependency-light investigation path."""
import json
import unittest
from genai.ingestion.evidence import Evidence, EvidenceStore
from genai.reporting.draft import draft_report
from genai.agents.workflow import investigate
from genai.providers.base import Generation
from ml.models.temporal import TemporalState


class SafeFakeProvider:
    name = 'test-provider'
    def generate(self, prompt, max_output_tokens):
        self.prompt = prompt
        return Generation(json.dumps({'summary': 'One accessible record is available.',
                                      'claims': [{'text': 'Record states transfer.', 'evidence_ids': ['visible']}],
                                      'missing_information': ['No model score is available.']}),
                          self.name, 'fixture', 12, 30)


class IntegrationReleaseTests(unittest.TestCase):
    def test_temporal_prediction_then_delayed_release(self):
        rows = [
            {'id': 'elliptic:a', 'step': 1, 'observed_step': 1, 'label': 1, 'label_available_step': 3},
            {'id': 'elliptic:b', 'step': 2, 'observed_step': 2, 'label': 0, 'label_available_step': 2},
        ]
        state = TemporalState('elliptic', 'model-v1')
        scored = state.predict_step(1, rows, [], lambda *_: .7)
        self.assertEqual([item['transaction_id'] for item in scored], ['elliptic:a'])
        self.assertEqual(state.release_labels(1, rows), [])
        state.predict_step(2, rows, [], lambda *_: .2)
        self.assertEqual(state.release_labels(2, rows), [{'transaction_id': 'elliptic:b', 'label': 0, 'available_step': 2}])
        self.assertEqual(state.release_labels(3, rows)[0]['transaction_id'], 'elliptic:a')

    def test_scoped_evidence_retrieval_report_and_workflow(self):
        store = EvidenceStore()
        visible = Evidence('visible', 'v1', 'workspace', 'case-a', 'note', 'transfer record verified', 2)
        hidden = Evidence('hidden', 'v1', 'workspace', 'case-b', 'note', 'transfer account secret', 2)
        future = Evidence('future', 'v1', 'workspace', 'case-a', 'note', 'transfer later event', 8)
        for item in (visible, hidden, future): store.add(item)
        selected = store.retrieve(['transfer'], 'workspace', 'case-a', cutoff=4)
        self.assertEqual([item.evidence_id for item in selected], ['visible'])
        provider = SafeFakeProvider()
        outcome = investigate('case-a', 'case-a',
                              lambda case_id, scope: selected if case_id == scope else (_ for _ in ()).throw(PermissionError()),
                              lambda case_id, evidence, scope: draft_report(case_id, 'review requested', evidence,
                                                                           'workspace', scope, provider))
        self.assertEqual(outcome.status, 'draft_ready')
        self.assertEqual(outcome.report['claims'][0]['status'], 'supported')
        self.assertTrue(outcome.report['human_review_required'])
        self.assertNotIn('secret', provider.prompt)

    def test_unauthorized_workflow_fails_before_evidence_or_provider(self):
        called = []
        outcome = investigate('case-a', 'case-b', lambda *_: (_ for _ in ()).throw(PermissionError()),
                              lambda *_: called.append('report'))
        self.assertEqual(outcome.status, 'denied')
        self.assertEqual(called, [])


if __name__ == '__main__': unittest.main()
