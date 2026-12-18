"""Design consistency checks, not API implementation or full OpenAPI validation."""
import importlib.util
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('build_contracts', ROOT / 'scripts/build_contracts.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)

class DesignContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads((ROOT / 'packages/contracts/openapi.json').read_text())

    def operations(self):
        for path, methods in self.doc['paths'].items():
            for method, op in methods.items():
                yield path, method, op

    def test_generated_contract_has_no_drift(self):
        self.assertEqual(self.doc, builder.build())

    def test_every_reference_resolves(self):
        def walk(value):
            if isinstance(value, dict):
                if '$ref' in value:
                    self.assertTrue(value['$ref'].startswith('#/'))
                    target = self.doc
                    for part in value['$ref'][2:].split('/'):
                        target = target[part]
                for child in value.values():
                    walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)
        walk(self.doc)

    def test_private_operations_require_auth_and_access_policy(self):
        public = {'/health', '/api/v1/auth/login'}
        self.assertEqual(self.doc['security'], [{'sessionCookie': []}])
        for path, method, op in self.operations():
            self.assertIn('x-access-policy', op)
            if path not in public:
                self.assertNotEqual(op.get('security', self.doc['security']), [], path)
                if method in {'post', 'patch'}:
                    required = {p['name'] for p in op['parameters'] if p.get('required')}
                    self.assertTrue({'Idempotency-Key', 'X-CSRF-Token'} <= required, path)

    def test_paths_and_operation_ids_are_consistent(self):
        ids = []
        for path, _, op in self.operations():
            ids.append(op['operationId'])
            expected = set(re.findall(r'{(\w+)}', path))
            actual = {p['name'] for p in op['parameters'] if p['in'] == 'path' and p.get('required')}
            self.assertEqual(expected, actual)
            for response in op['responses'].values():
                self.assertIn('description', response)
        self.assertEqual(len(ids), len(set(ids)))

    def test_domain_boundaries_are_explicit(self):
        schemas = self.doc['components']['schemas']
        self.assertEqual(len(schemas['Cutoff']['oneOf']), 2)
        self.assertEqual(schemas['Prediction']['properties']['probability']['maximum'], 1)
        self.assertEqual(schemas['TransactionInput']['properties']['amount']['type'], 'string')
        self.assertNotIn('reviewer_id', schemas['FeedbackCreate']['properties'])
        self.assertNotIn('label_available_at', schemas['FeedbackCreate']['properties'])
        self.assertTrue({'validation_run_id', 'expected_champion_id', 'expected_generation'} <= set(schemas['Promotion']['required']))

    def test_lists_and_graphs_are_bounded(self):
        for _, _, op in self.operations():
            for parameter in op['parameters']:
                if parameter['name'] == 'limit':
                    self.assertEqual(parameter['schema']['maximum'], 100)
        graph = self.doc['components']['schemas']['Graph']['properties']
        self.assertEqual(graph['nodes']['maxItems'], 200)
        self.assertEqual(graph['edges']['maxItems'], 500)
        self.assertIn('watermark', graph)

    def test_slow_mutations_return_jobs(self):
        for path in ['/api/v1/transactions/ingest', '/api/v1/predictions', '/api/v1/assistant/query', '/api/v1/investigations/{id}/analyze']:
            result = self.doc['paths'][path]['post']['responses']['202']['content']['application/json']['schema']
            self.assertEqual(result, {'$ref': '#/components/schemas/Job'})

if __name__ == '__main__':
    unittest.main()
