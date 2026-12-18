# Requirements and acceptance criteria

All criteria below are planned acceptance tests, not passed tests. Owner roles refer to responsibilities, not assigned people.

| ID | User story / requirement | Acceptance evidence | Phase |
| --- | --- | --- | --- |
| FR-01 | Operator imports transactions safely | Valid input persists once; duplicate idempotency key does not duplicate records; invalid schema returns field errors and no partial batch unless explicitly requested | 2,15 |
| FR-02 | Analyst receives reproducible risk | Score in [0,1] with model, data, feature versions and event cutoff; unavailable model yields explicit error | 3–6,15 |
| FR-03 | Investigator explores graph history | Node type, edge type and provenance visible; future edges excluded; bounded pagination and expansion | 4,16 |
| FR-04 | Investigator triages cases | Authorized assignment and state transitions; concurrent edits detected; all dispositions attributed and timestamped | 15–16 |
| FR-05 | Investigator understands prediction | Explanation identifies method, feature/subgraph evidence and limitations for the same prediction/model | 10 |
| FR-06 | Engineer monitors drift | Events distinguish unlabeled shifts from verified performance degradation; method, score, window and label count recorded | 7 |
| FR-07 | Engineer controls adaptation | Exactly one no/partial/full action with reason, budget reservation, label count, estimated and actual cost; failed candidates do not replace champion | 9 |
| FR-08 | Analyst retrieves historical cases | Authorized results preserve source IDs, version, time and relevance; no-result state supported | 11–12 |
| FR-09 | Investigator queries assistant | Answer cites accessible evidence or abstains; provider unavailable state is honest; injection tests cannot grant tools or expose secrets | 13–14 |
| FR-10 | Investigator creates report | Structured validated draft with claims, evidence, missing information and review status; unsupported claims flagged; export preserves citations | 13–16 |
| FR-11 | Reviewer submits feedback | Reviewer identity, source, disposition and availability time retained; predictions never become verified labels automatically | 8,15 |
| FR-12 | Engineer compares model versions | Same split and metric definitions; lineage and artifact hashes; rollback restores known version atomically | 9,15 |
| FR-13 | Researcher repeats experiments | Seed/config/data/environment hashes and raw outputs reproduce metrics within declared tolerance | 18 |
| FR-14 | Admin manages access | Role matrix denies unauthorized writes and reads including retrieval; permission changes audited | 15,17 |
| NFR-01 | Security | Auth/session expiry, deny-by-default authorization, parameterized queries, secret redaction and dependency review validated | 17,19 |
| NFR-02 | Privacy | Synthetic/public permitted data only; retention rules delete derived indexes and artifacts or record lawful retention exception | 17 |
| NFR-03 | Reliability | Restart resumes jobs idempotently; failed training leaves serving model intact; database backup/restore exercised | 1,20 |
| NFR-04 | Maintainability | Typed boundary contracts, migration discipline, lint/type checks and unit/integration tests in CI | 1 onward |
| NFR-05 | Reproducibility | Dataset checksums, exact environments, deterministic fixture, temporal split manifests, code revision and run manifests | 2 onward |
| NFR-06 | Scale | Measure 10 requests/sec for five minutes on declared demo hardware with p95 ordinary read latency <500 ms and error rate <1%; excludes model training/LLM jobs | 18–20 |
| NFR-07 | Accessibility | Keyboard-only core flow, focus order, labeled controls, contrast, screen-reader review at desktop/tablet/mobile sizes | 16,19 |
| NFR-08 | Observability | Correlation IDs join API/jobs/model decisions; latency/error/queue metrics without raw sensitive content | 15,20 |
| NFR-09 | Auditability | Actor, action, object/version, timestamp and outcome for feedback, access changes, reports and promotions; append-only application permissions | 15,17 |

Performance numbers are proposed demo targets, not measured results or production SLAs. Phase 1 must define load fixtures, hardware and resource ceilings before benchmarking.

## Phase 0 gate

- Existing repository and environment inspected; unknowns recorded.
- PRD covers all six personas, functional/nonfunctional requirements and constraints.
- Research protocol distinguishes hypotheses, achieved results and overlap with existing research.
- Literature matrix includes source links and verification limits; no unsupported journal quartiles.
- Requested engineering references inventoried with exact commits/licenses where accessible, adoption decisions and unresolved checks.
- Architecture proposal, compatibility plan and phase roadmap available.
- Local documentation checks run and recorded; no implementation tests claimed.
- Stop for user instruction before Phase 1.
