"""Build the design-time OpenAPI contract; no server implementation is generated."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def ref(name):
    return {'$ref': '#/components/schemas/' + name}

def obj(properties, required=None):
    return {'type': 'object', 'additionalProperties': False, 'properties': properties,
            'required': list(properties) if required is None else required}

def string(**kwargs):
    return {'type': 'string', **kwargs}

def array(item, **kwargs):
    return {'type': 'array', 'items': item, **kwargs}

ID = string(format='uuid')
TIME = string(format='date-time')
HASH = string(pattern='^[0-9a-f]{64}$')
SCORE = {'type': 'number', 'minimum': 0, 'maximum': 1}
VERSION = {'type': 'integer', 'minimum': 1}

def build():
    s = {}
    s['Cutoff'] = {'oneOf': [obj({'kind': {'const': 'step', 'type': 'string'}, 'step': {'type': 'integer', 'minimum': 0}}), obj({'kind': {'const': 'instant', 'type': 'string'}, 'at': TIME})]}
    s['Error'] = obj({'code': string(), 'message': string(), 'request_id': ID,
                      'details': array(obj({'field': string(), 'reason': string()}))})
    s['Health'] = obj({'status': string(enum=['ok', 'degraded']), 'request_id': ID})
    s['Login'] = obj({'email': string(format='email'), 'password': string(minLength=1, maxLength=1024)})
    s['User'] = obj({'id': ID, 'email': string(format='email'), 'role': string(enum=['investigator', 'risk_analyst', 'compliance_analyst', 'ml_engineer', 'administrator', 'researcher']), 'disabled': {'type': 'boolean'}, 'version': VERSION})
    s['Session'] = obj({'user': ref('User'), 'expires_at': TIME, 'csrf_token': string()})
    s['UserUpdate'] = obj({'role': s['User']['properties']['role'], 'disabled': {'type': 'boolean'}, 'expected_version': VERSION})
    s['TransactionInput'] = obj({'source_id': string(minLength=1, maxLength=200), 'event': ref('Cutoff'),
        'amount': string(pattern='^[0-9]{1,16}(\\.[0-9]{1,8})?$'), 'currency': string(pattern='^[A-Z]{3}$'),
        'source_entity_id': string(), 'target_entity_id': string()}, ['source_id', 'event'])
    s['Transaction'] = obj({'id': ID, 'dataset_version_id': ID, 'source': ref('TransactionInput'), 'observed_at': TIME, 'source_hash': HASH})
    s['Ingest'] = obj({'dataset_version_id': ID, 'transactions': array(ref('TransactionInput'), minItems=1, maxItems=1000)})
    s['Job'] = obj({'id': ID, 'kind': string(), 'status': string(enum=['queued', 'running', 'succeeded', 'failed', 'cancelled']),
        'created_at': TIME, 'attempt': {'type': 'integer', 'minimum': 0}, 'result_id': {'type': ['string', 'null'], 'format': 'uuid'},
        'result_kind': {'type': ['string', 'null'], 'enum': ['ingestion', 'prediction', 'report', 'document', None]},
        'error': {'oneOf': [ref('Error'), {'type': 'null'}]}})
    s['PredictionRequest'] = obj({'transaction_id': ID, 'model_version_id': ID, 'cutoff': ref('Cutoff')}, ['transaction_id', 'cutoff'])
    s['Prediction'] = obj({'id': ID, 'transaction_id': ID, 'model_version_id': ID, 'snapshot_id': ID, 'probability': SCORE,
        'threshold': SCORE, 'predicted_at': TIME, 'cutoff': ref('Cutoff'), 'feature_schema_hash': HASH})
    s['Alert'] = obj({'id': ID, 'prediction_id': ID, 'severity': string(enum=['low', 'medium', 'high']),
        'status': string(enum=['open', 'assigned', 'reviewed', 'dismissed']), 'version': VERSION})
    s['AlertUpdate'] = obj({'status': s['Alert']['properties']['status'], 'expected_version': VERSION, 'reason': string(minLength=1)})
    s['CaseCreate'] = obj({'title': string(minLength=1, maxLength=200), 'alert_ids': array(ID, minItems=1, maxItems=100), 'assignee_id': ID})
    s['Investigation'] = obj({'id': ID, 'title': string(), 'assignee_id': ID, 'status': string(enum=['open', 'in_review', 'closed']), 'version': VERSION, 'created_at': TIME})
    s['CaseUpdate'] = obj({'status': s['Investigation']['properties']['status'], 'assignee_id': ID, 'expected_version': VERSION})
    s['Note'] = obj({'id': ID, 'case_id': ID, 'author_id': ID, 'text': string(), 'created_at': TIME})
    s['NoteCreate'] = obj({'text': string(minLength=1, maxLength=10000), 'expected_version': VERSION})
    s['FeedbackCreate'] = obj({'transaction_id': ID, 'disposition': string(enum=['illicit', 'licit', 'unknown']),
        'evidence_ids': array(ID, minItems=1), 'reason': string(minLength=1, maxLength=4000), 'expected_version': VERSION})
    s['Feedback'] = obj({'id': ID, 'case_id': ID, 'reviewer_id': ID, 'transaction_id': ID,
        'disposition': s['FeedbackCreate']['properties']['disposition'], 'reviewed_at': TIME, 'label_available_at': TIME})
    s['Evidence'] = obj({'id': ID, 'kind': string(enum=['transaction', 'graph_path', 'document', 'explanation', 'feedback']),
        'source_id': string(), 'source_version': string(), 'locator': string(), 'content_sha256': HASH, 'cutoff': ref('Cutoff')})
    s['GraphNode'] = obj({'id': ID, 'kind': string(enum=['transaction', 'account', 'merchant', 'device']), 'source_id': string()})
    s['GraphEdge'] = obj({'id': ID, 'source': ID, 'target': ID, 'kind': string(enum=['FLOWS_TO', 'SENDS', 'RECEIVED_BY', 'AT_MERCHANT', 'USES_DEVICE']), 'evidence_id': ID})
    s['Graph'] = obj({'dataset_version_id': ID, 'cutoff': ref('Cutoff'), 'projection_version': string(), 'watermark': ref('Cutoff'),
        'nodes': array(ref('GraphNode'), maxItems=200), 'edges': array(ref('GraphEdge'), maxItems=500), 'truncated': {'type': 'boolean'}, 'next_cursor': {'type': ['string', 'null']}})
    s['Explanation'] = obj({'prediction_id': ID, 'model_version_id': ID, 'method': string(), 'method_version': string(),
        'evidence_ids': array(ID), 'contributions': array(obj({'feature': string(), 'value': {'type': 'number'}})), 'limitations': array(string())})
    s['DriftEvent'] = obj({'id': ID, 'model_version_id': ID, 'method': string(), 'signal_kind': string(enum=['covariate', 'prediction_shift', 'label_shift', 'verified_performance']),
        'score': {'type': 'number'}, 'verified_label_count': {'type': 'integer', 'minimum': 0}, 'cutoff': ref('Cutoff')})
    s['Metric'] = obj({'name': string(), 'value': {'type': ['number', 'null']}, 'undefined_reason': {'type': ['string', 'null']}, 'support': {'type': 'integer', 'minimum': 0}})
    s['Model'] = obj({'id': ID, 'kind': string(), 'status': string(enum=['registered', 'training', 'failed', 'candidate', 'validating', 'rejected', 'approved', 'serving', 'retired', 'quarantined']), 'artifact_sha256': {'type': ['string', 'null'], 'pattern': '^[0-9a-f]{64}$'}, 'feature_schema_hash': HASH, 'metrics': array(ref('Metric'))})
    s['Promotion'] = obj({'validation_run_id': ID, 'expected_champion_id': ID, 'expected_generation': VERSION, 'reason': string(minLength=1)})
    s['Adaptation'] = obj({'id': ID, 'model_version_id': ID, 'action': string(enum=['no_update', 'partial_update', 'full_retrain']), 'reason': string(),
        'estimated_seconds': {'type': 'number', 'minimum': 0}, 'actual_seconds': {'type': ['number', 'null'], 'minimum': 0}, 'cutoff': ref('Cutoff'), 'policy_version': string()})
    s['DocumentCreate'] = obj({'title': string(minLength=1, maxLength=200), 'text': string(minLength=1, maxLength=100000), 'case_id': ID})
    s['Document'] = obj({'id': ID, 'title': string(), 'version': VERSION, 'content_sha256': HASH, 'case_id': ID})
    s['AnalysisRequest'] = obj({'expected_version': VERSION, 'cutoff': ref('Cutoff')})
    s['AssistantQuery'] = obj({'case_id': ID, 'question': string(minLength=1, maxLength=4000), 'cutoff': ref('Cutoff')})
    s['Claim'] = obj({'text': string(), 'evidence_ids': array(ID), 'status': string(enum=['supported', 'unsupported', 'contradicted', 'unverified'])})
    s['Report'] = obj({'id': ID, 'case_id': ID, 'revision': VERSION, 'status': string(enum=['draft', 'reviewed', 'rejected']),
        'summary': string(), 'claims': array(ref('Claim')), 'missing_information': array(string()), 'suggested_steps': array(string()), 'human_review_required': {'type': 'boolean'}})
    s['ReportReview'] = obj({'decision': string(enum=['reviewed', 'rejected']), 'expected_version': VERSION, 'notes': string(minLength=1, maxLength=4000)})
    s['Experiment'] = obj({'id': ID, 'status': string(enum=['queued', 'running', 'completed', 'failed']), 'code_sha': string(pattern='^[0-9a-f]{40}$'), 'config_sha256': HASH, 'dataset_sha256': HASH, 'split_sha256': HASH, 'seed': {'type': 'integer'}, 'metrics': array(ref('Metric'))})
    s['AuditEvent'] = obj({'id': ID, 'actor_id': ID, 'action': string(), 'object_id': string(), 'occurred_at': TIME, 'request_id': ID, 'outcome': string()})
    paths = {}

    def route(method, path, name, output=None, request=None, role='read', status='200', listing=False, public=False):
        params = []
        import re
        for field in re.findall(r'{(\w+)}', path):
            params.append({'name': field, 'in': 'path', 'required': True, 'schema': ID})
        if listing:
            params += [{'name': 'limit', 'in': 'query', 'schema': {'type': 'integer', 'minimum': 1, 'maximum': 100, 'default': 25}}, {'name': 'cursor', 'in': 'query', 'schema': string(maxLength=2048)}]
            page = output + 'Page'
            s[page] = obj({'items': array(ref(output), maxItems=100), 'next_cursor': {'type': ['string', 'null']}})
            output = page
        if method in ['post', 'patch'] and not public:
            params += [{'name': 'Idempotency-Key', 'in': 'header', 'required': True, 'schema': string(minLength=8, maxLength=128)}, {'name': 'X-CSRF-Token', 'in': 'header', 'required': True, 'schema': string()}]
        response = {'description': 'Accepted asynchronous job' if status == '202' else 'Successful response'}
        if status == '202':
            response['headers'] = {'Location': {'description': 'Job polling resource', 'schema': string(format='uri-reference')}}
        if output:
            response['content'] = {'application/json': {'schema': ref(output)}}
        op = {'operationId': name, 'summary': name, 'x-access-policy': role, 'parameters': params,
              'responses': {status: response, 'default': {'description': 'Structured failure; see API error catalog', 'content': {'application/json': {'schema': ref('Error')}}}}}
        if public:
            op['security'] = []
        if request:
            op['requestBody'] = {'required': True, 'content': {'application/json': {'schema': ref(request)}}}
        paths.setdefault(path, {})[method] = op

    route('get', '/health', 'health', 'Health', public=True, role='public')
    route('post', '/api/v1/auth/login', 'login', 'Session', 'Login', public=True, role='public')
    route('post', '/api/v1/auth/logout', 'logout', status='204', role='authenticated')
    route('get', '/api/v1/auth/session', 'session', 'Session', role='authenticated')
    route('get', '/api/v1/users', 'listUsers', 'User', role='administrator', listing=True)
    route('patch', '/api/v1/users/{id}', 'updateUser', 'User', 'UserUpdate', role='administrator')
    route('get', '/api/v1/transactions', 'listTransactions', 'Transaction', listing=True)
    route('get', '/api/v1/transactions/{id}', 'getTransaction', 'Transaction')
    route('post', '/api/v1/transactions/ingest', 'ingestTransactions', 'Job', 'Ingest', role='operator', status='202')
    route('post', '/api/v1/predictions', 'createPrediction', 'Job', 'PredictionRequest', role='operator', status='202')
    route('get', '/api/v1/predictions/{id}', 'getPrediction', 'Prediction')
    route('get', '/api/v1/jobs/{id}', 'getJob', 'Job', role='job_owner')
    route('get', '/api/v1/alerts', 'listAlerts', 'Alert', listing=True)
    route('get', '/api/v1/alerts/{id}', 'getAlert', 'Alert')
    route('patch', '/api/v1/alerts/{id}', 'updateAlert', 'Alert', 'AlertUpdate', role='investigator')
    route('get', '/api/v1/graphs/{entity_id}', 'getGraph', 'Graph')
    paths['/api/v1/graphs/{entity_id}']['get']['parameters'] += [
        {'name': 'dataset_version_id', 'in': 'query', 'required': True, 'schema': ID},
        {'name': 'cutoff', 'in': 'query', 'required': True, 'content': {'application/json': {'schema': ref('Cutoff')}}},
        {'name': 'depth', 'in': 'query', 'schema': {'type': 'integer', 'minimum': 1, 'maximum': 2, 'default': 1}},
        {'name': 'cursor', 'in': 'query', 'schema': string(maxLength=2048)}]
    route('get', '/api/v1/explanations/{prediction_id}', 'getExplanation', 'Explanation')
    route('get', '/api/v1/drift/events', 'listDriftEvents', 'DriftEvent', role='model_read', listing=True)
    route('get', '/api/v1/models', 'listModels', 'Model', role='model_read', listing=True)
    route('post', '/api/v1/models/{id}/promote', 'promoteModel', 'Model', 'Promotion', role='ml_engineer')
    route('get', '/api/v1/adaptations', 'listAdaptations', 'Adaptation', role='model_read', listing=True)
    route('get', '/api/v1/investigations', 'listInvestigations', 'Investigation', listing=True)
    route('post', '/api/v1/investigations', 'createInvestigation', 'Investigation', 'CaseCreate', role='investigator', status='201')
    route('get', '/api/v1/investigations/{id}', 'getInvestigation', 'Investigation')
    route('patch', '/api/v1/investigations/{id}', 'updateInvestigation', 'Investigation', 'CaseUpdate', role='investigator')
    route('post', '/api/v1/investigations/{id}/notes', 'createNote', 'Note', 'NoteCreate', role='investigator', status='201')
    route('post', '/api/v1/investigations/{id}/feedback', 'submitFeedback', 'Feedback', 'FeedbackCreate', role='investigator', status='201')
    route('post', '/api/v1/investigations/{id}/analyze', 'analyzeCase', 'Job', 'AnalysisRequest', role='investigator', status='202')
    route('post', '/api/v1/assistant/query', 'queryAssistant', 'Job', 'AssistantQuery', role='investigator', status='202')
    route('get', '/api/v1/evidence/{id}', 'getEvidence', 'Evidence')
    route('get', '/api/v1/documents', 'listDocuments', 'Document', listing=True)
    route('post', '/api/v1/documents', 'createDocument', 'Job', 'DocumentCreate', role='investigator', status='202')
    route('get', '/api/v1/reports/{id}', 'getReport', 'Report')
    route('post', '/api/v1/reports/{id}/review', 'reviewReport', 'Report', 'ReportReview', role='reviewer')
    route('get', '/api/v1/experiments', 'listExperiments', 'Experiment', role='model_read', listing=True)
    route('get', '/api/v1/audit', 'listAudit', 'AuditEvent', role='audit_read', listing=True)
    # Explicit filter allowlists; arbitrary field names and SQL fragments are rejected.
    for path, filters in {
        '/api/v1/transactions': [('dataset_version_id', ID), ('from_step', {'type': 'integer', 'minimum': 0}), ('to_step', {'type': 'integer', 'minimum': 0}), ('sort', string(enum=['event_asc', 'event_desc']))],
        '/api/v1/alerts': [('status', s['Alert']['properties']['status'])],
        '/api/v1/investigations': [('status', s['Investigation']['properties']['status']), ('assignee_id', ID)],
    }.items():
        paths[path]['get']['parameters'] += [{'name': k, 'in': 'query', 'schema': v} for k, v in filters]
    return {'openapi': '3.1.0', 'info': {'title': 'FraudGraph AI design contract', 'version': '0.1.0', 'description': 'Phase 1 design only. No endpoints are implemented.'},
            'security': [{'sessionCookie': []}], 'paths': paths,
            'components': {'securitySchemes': {'sessionCookie': {'type': 'apiKey', 'in': 'cookie', 'name': 'fg_session'}}, 'schemas': s}}

if __name__ == '__main__':
    path = ROOT / 'packages/contracts/openapi.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(build(), indent=2) + '\n', encoding='utf-8')
    print(f'Wrote {path.relative_to(ROOT)}')
