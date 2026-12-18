# Threat model

Design analysis, not a security certification. Assets: case evidence, user credentials/session secrets, labels, dataset rights, model artifacts, experiment integrity, compute budget and audit trail. Actors: permitted investigators/researchers/admins, malicious authenticated users, external attackers, poisoned data/document sources and compromised dependencies/providers.

Trust boundaries: browser to authenticated API; API to storage; worker to artifact loader; retrieved content to LLM; LLM output to report; human feedback to verified learning labels. Source documents and model-generated text remain untrusted across all boundaries.

| Threat | Boundary / abuse | Designed control | Required test / residual risk |
| --- | --- | --- | --- |
| Spoofing | Stolen sessions, weak passwords, role spoofing | Server sessions with hashed tokens, modern password hashing implementation, expiry/revocation, secure cookies, CSRF/origin validation; server-derived actor identity | Logout/revocation and session rotation tests; credential theft remains possible |
| Unauthorized disclosure | ID enumeration, cross-case graph expansion, retrieval leakage | Scope-filter before query/traversal and at citation resolution; opaque 404; exports recheck permission | Two-user denial tests across API, jobs, graph and evidence; administrator has no implicit case access |
| Injection | SQL/Cypher, HTML report payloads, document prompt injection | Parameterized query templates, sanitized rendered text, tool allowlist, untrusted text delimiters and source validation | Adversarial documents and markup; test unauthorized tool request cannot execute |
| Evidence tampering | Changed source behind citation, spoofed verified feedback | Immutable versions/hashes, source locator checks, human attribution, append-only corrections | Hash mismatch invalidates support; conflicting labels require adjudication |
| Artifact execution | Pickle/remote model loading or malicious dependency | Load only locally produced allowlisted artifacts with hashes; avoid untrusted executable serialization; review dependency pins and install scripts | Reject remote/unapproved model path; hashes prove integrity, not benign behavior |
| Resource exhaustion | Huge import/graph query, cyclic agents, retraining storms | Request/graph limits, job quotas, deadlines, token budgets, cost reservation and bounded workers | Boundary inputs, retry storms and concurrent budget tests |
| Repudiation | Deleted review/promotion history | Restricted append-only audit writes, actor/time/request IDs, protected backup export | Mutation attempt denied; database administrator still a privileged trust risk |
| Training leakage | Future features/labels or final-test tuning | Availability contracts, fixed split manifest, replay ordering and artifact lineage | Adversarial future-edge/late-label tests; anonymous source feature semantics still need audit |
| Provider disclosure | Sensitive evidence sent externally | Disabled by default; minimal approved fields and explicit provider configuration; redact logs | Capture mocked outbound payload and assert exclusions; provider retention terms require review |
| Retention failure | Deleted records survive indexes/backups | Versioned deletion/redaction jobs, projection tombstones, backup expiry | Verify deletion across graph/vector caches; legal retention policy remains deployment-specific |

Secrets: environment/runtime secret store, no committed credentials, redact authorization/cookie/source payload fields. Audit and telemetry use object IDs/hashes rather than raw evidence. Configuration validation fails closed for unsafe public deployment. CORS stays same-origin by default. Public service deployment requires TLS and completed security tests.

Proposed demo retention: session expiry immediately enforced; request idempotency records 24 hours; failed-job diagnostics 7 days; synthetic operational records 30 days; reproducible research artifacts retained by explicit run manifest. Real-data retention requires an approved deployment policy before ingestion, never these demo defaults. Human review cannot override source permissions. No compliance or banking readiness claim is made.
