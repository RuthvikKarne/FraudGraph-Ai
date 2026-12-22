import unittest
try:
    from fastapi.testclient import TestClient
    from apps.api.main import app
    AVAILABLE=True
except ImportError:AVAILABLE=False

@unittest.skipUnless(AVAILABLE,'Install requirements-api.txt')
class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.client=TestClient(app)
    def test_health_and_request_id(self):
        r=self.client.get('/health');self.assertEqual(r.status_code,200);self.assertIn('X-Request-ID',r.headers)
    def test_explicit_unavailable_and_empty_states(self):
        self.assertEqual(self.client.post('/api/v1/assistant/query',json={'question':'test'}).json()['status'],'provider_unavailable')
        self.assertIsInstance(self.client.get('/api/v1/models').json()['items'],list)
    def test_validation_and_error_contract(self):
        r=self.client.post('/api/v1/assistant/query',json={'question':''})
        self.assertEqual(r.status_code,422)
        r=self.client.get('/api/v1/graphs/not-a-uuid')
        self.assertEqual(r.status_code,422)
        r=self.client.get('/api/v1/graphs/00000000-0000-0000-0000-000000000001')
        self.assertEqual(r.status_code,404);self.assertIn('request_id',r.json())
        self.assertEqual(r.json()['code'],'http_error')
    def test_security_headers_and_validation_redaction(self):
        r=self.client.post('/api/v1/assistant/query',json={'question':''})
        self.assertEqual(r.json()['code'],'validation_error')
        self.assertNotIn('input',str(r.json()).lower())
        r=self.client.get('/health')
        self.assertEqual(r.headers['X-Content-Type-Options'],'nosniff')
        self.assertEqual(r.headers['X-Frame-Options'],'DENY')
        self.assertEqual(r.headers['Cache-Control'],'no-store')
    def test_request_body_limit(self):
        r=self.client.post('/api/v1/assistant/query',content=b'x'*16385,headers={'content-type':'application/json','content-length':'16385'})
        self.assertEqual(r.status_code,413)
    def test_local_ui_cors_and_untrusted_origin_denial(self):
        r=self.client.options('/api/v1/status',headers={'Origin':'http://127.0.0.1:5173','Access-Control-Request-Method':'GET'})
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.headers['access-control-allow-origin'],'http://127.0.0.1:5173')
        r=self.client.options('/api/v1/status',headers={'Origin':'https://untrusted.example','Access-Control-Request-Method':'GET'})
        self.assertNotIn('access-control-allow-origin',r.headers)
    def test_dynamic_graph_snapshot_respects_cutoff_and_delayed_labels(self):
        r=self.client.get('/api/v1/graphs?cutoff=1')
        self.assertEqual(r.status_code,200)
        data=r.json()
        self.assertTrue(data['synthetic'])
        self.assertEqual(data['cutoff'],1)
        self.assertEqual(len(data['nodes']),10)
        self.assertEqual(len(data['edges']),9)
        self.assertTrue(all(node['label'] is None for node in data['nodes']))
        later=self.client.get('/api/v1/graphs?cutoff=5').json()
        self.assertEqual(len(later['nodes']),50)
        self.assertTrue(any(node['label'] is not None for node in later['nodes']))
    def test_dynamic_graph_center_and_bounds(self):
        identity='synthetic:tx:0000'
        data=self.client.get(f'/api/v1/graphs?cutoff=3&center={identity}&hops=1').json()
        self.assertEqual(data['center'],identity)
        self.assertGreaterEqual(len(data['nodes']),2)
        self.assertEqual(self.client.get('/api/v1/graphs?cutoff=50').status_code,422)
        self.assertEqual(self.client.get('/api/v1/graphs?cutoff=3&center=missing').status_code,404)
    def test_local_gcn_registry_and_prediction_endpoint(self):
        models=self.client.get('/api/v1/models').json()['items']
        ids={item['version'] for item in models}
        if 'elliptic-gcn-run-1' not in ids:
            self.skipTest('Local GCN artifact is not present in this checkout')
        self.assertTrue(self.client.get('/api/v1/status').json()['model_available'])
        result=self.client.get('/api/v1/predictions?step=35').json()
        self.assertEqual(result['model_id'],'elliptic-gcn-run-1')
        self.assertTrue(result['human_review_required'])
        self.assertTrue(all('label' not in item for item in result['items']))
        self.assertTrue(all(0<=item['risk_score']<=1 for item in result['items']))
        self.assertEqual(self.client.get('/api/v1/predictions?step=50').status_code,422)

if __name__=='__main__':unittest.main()
