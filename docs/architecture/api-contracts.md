# API behavior and contract

The [OpenAPI 3.1.0 document](../../packages/contracts/openapi.json) is the machine-readable design baseline. See the [OpenAPI specification](https://spec.openapis.org/oas/v3.1.0.html) for schema semantics. It is generated from `scripts/build_contracts.py`; edit that source and regenerate together. At backend implementation time, export FastAPI's contract and compare it against this baseline before replacing the generator. Do not maintain two divergent sources.

## HTTP conventions

Base prefix `/api/v1`; only `/health` and login are public. UUID identifiers, UTC date-time strings, numeric probabilities, decimal amount strings and discriminated step/instant cutoffs are validated. All errors share code/message/request_id/details. Do not expose stack traces or sensitive source text. Health exposes minimal liveness only, not deployment internals. Later readiness must require operational access.

List responses use items/next_cursor, default 25, maximum 100. Cursor signs the stable sort tie-breaker UUID, scope, filters and snapshot watermark; tampering, filter changes or expired cursors return 422. Default ordering is created_at descending with UUID tie-breaker; transactions use event order. Count queries are optional and not promised. Unknown query parameters fail validation. Time filtering must use the dataset's temporal kind; reversed ranges return 422.

Mutating authenticated requests require Idempotency-Key and X-CSRF-Token. Store key scope and canonical request-body hash for 24 hours; duplicates return original status/resource, mismatched body returns 409. After expiry, domain uniqueness constraints still prevent duplicate transactions/feedback side effects. Cookies are Secure/HttpOnly/SameSite=Lax with 30-minute idle and 8-hour absolute expiry (proposed defaults). Login validates Origin and login-CSRF protection before establishing a session. Logout revokes the server session. No browser localStorage credential storage.

202 means queued, not successful execution. Job has queued/running/succeeded/failed/cancelled states, bounded attempts, result_id and structured error. API returns Location to `/api/v1/jobs/{id}` for asynchronous operations; polling recommended every two seconds with backoff. Job owner or explicitly permitted operator may read it. Jobs cannot broaden the creator's scope; permissions are rechecked at execution and result access. Expired/revoked permissions fail jobs safely.

## Error catalog

| HTTP | Code examples | Meaning |
| --- | --- | --- |
| 401 | unauthenticated, session_expired | No valid authenticated session |
| 403 | forbidden, csrf_invalid | Authenticated but action/scope denied |
| 404 | not_found | Resource missing or inaccessible; avoid ID enumeration |
| 409 | idempotency_conflict, version_conflict, stale_champion | Concurrent state/body mismatch |
| 413 | payload_too_large | Input byte/row limits exceeded |
| 422 | validation_error, incompatible_cutoff, invalid_transition | Invalid domain input |
| 429 | rate_limited | Retry-After supplied; no job enqueued |
| 503 | model_unavailable, provider_unavailable, projection_stale | Required capability not available |
| 500 | internal_error | Opaque error with correlation ID; no secret text |

Initial rate limits: 60 reads/minute and 10 writes/minute per user; login 5/minute per account/IP with bounded lockout; expensive analysis maximum one active per case. Limits require load/security testing before release.

## Access policy aliases

OpenAPI `x-access-policy` records these aliases; they are design annotations, not an authorization implementation.

| Alias | Eligible role and additional scope |
| --- | --- |
| read | Investigator for assigned cases/datasets; risk analyst for explicitly granted transactions; compliance for approved artifacts; researcher only deidentified research scope |
| operator | ML engineer or administrator with dataset ingestion/inference permission |
| investigator | Investigator assigned to case; creation requires access to every referenced alert; assignment target must be authorized |
| reviewer | Assigned investigator or compliance analyst granted report-review capability |
| model_read | ML engineer, researcher or risk analyst within allowed experiment/data scope |
| ml_engineer | Explicit model-release permission plus passed validation; role alone cannot bypass gate |
| administrator | User/role administration; cannot implicitly read every investigation |
| audit_read | Administrator or compliance analyst with audit scope |
| job_owner | Creator or explicitly granted operator; underlying source ACL still applies |
| authenticated | Any active authenticated user, own session only |

Core transaction/alert/case/graph/prediction/explanation/drift/model/adaptation/document/assistant/report/experiment and administration groups are specified. Export formats and dataset-specific bulk-file upload contracts are deferred to their implementation phases; only text-document ingestion and bounded transaction JSON batches are defined now.

## Cross-field invariants

Amount/currency occur together. Account endpoints appear only in the synthetic adapter. Client cannot set reviewer identity, verified flags, label availability or model scores. Case mutation expected_version must equal current version. Report review rejects unresolved/contradicted claims unless a human explicitly resolves them with evidence and a new revision. Candidate promotion requires matching validation/model, passed gates, compatible feature schema, expected champion and generation. Empty-class metrics use null plus a reason; a number with undefined_reason is invalid. These business constraints need runtime tests beyond JSON Schema.
