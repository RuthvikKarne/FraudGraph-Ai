# Relational data model

Logical schema for Phase 15 migrations; no tables have been created. PostgreSQL is authoritative in full mode, SQLite in the single-user demo. UUID, UTC instant, decimal and JSON types require adapter parity tests. UUIDs must be validated at boundaries; decimal amounts serialize as strings.

```mermaid
erDiagram
    WORKSPACE ||--o{ MEMBERSHIP : scopes
    USER ||--o{ MEMBERSHIP : belongs
    USER ||--o{ SESSION : authenticates
    WORKSPACE ||--o{ DATASET_VERSION : owns
    DATASET_VERSION ||--o{ TRANSACTION : contains
    DATASET_VERSION ||--o{ GRAPH_ENTITY : defines
    GRAPH_ENTITY ||--o{ GRAPH_EDGE : source
    GRAPH_ENTITY ||--o{ GRAPH_EDGE : target
    DATASET_VERSION ||--o{ FEATURE_SNAPSHOT : derives
    FEATURE_SNAPSHOT ||--o{ PREDICTION : supports
    TRANSACTION ||--o{ PREDICTION : scored
    MODEL_VERSION ||--o{ PREDICTION : produces
    PREDICTION ||--o{ EXPLANATION : explains
    PREDICTION ||--o{ ALERT : triggers
    INVESTIGATION ||--o{ CASE_ALERT : groups
    ALERT ||--o{ CASE_ALERT : included
    INVESTIGATION ||--o{ CASE_NOTE : records
    INVESTIGATION ||--o{ FEEDBACK : verifies
    TRANSACTION ||--o{ FEEDBACK : labels
    INVESTIGATION ||--o{ REPORT : drafts
    REPORT ||--o{ CLAIM : contains
    CLAIM ||--o{ CLAIM_EVIDENCE : cites
    EVIDENCE ||--o{ CLAIM_EVIDENCE : supports
    DOCUMENT_VERSION ||--o{ EVIDENCE : supplies
    MODEL_VERSION ||--o{ DRIFT_EVENT : monitored
    ADAPTATION_DECISION ||--o{ JOB : schedules
    ADAPTATION_DECISION ||--o{ BUDGET_ENTRY : reserves
    EXPERIMENT ||--o{ MODEL_VERSION : trains
    MODEL_VERSION ||--o{ VALIDATION_RUN : evaluated
    MODEL_VERSION ||--o{ DEPLOYMENT : serves
    USER ||--o{ AUDIT_EVENT : acts
```

All domain rows carry workspace_id and created_at; child foreign keys include workspace_id to prevent cross-scope joins. Graph endpoint references additionally include dataset_version_id. Membership role and case/dataset scope authorize reads; a single workspace is provisioned initially without advertising multi-tenant support.

| Table | Key fields and constraints |
| --- | --- |
| user / membership / session | User UUID, normalized unique email, password_hash, disabled_at; unique (workspace,user); role enum; session token hash (never plaintext), expiry, revocation; authorization reevaluated after role change |
| dataset_version | UUID, adapter_kind, source_uri reference, content_sha256, license_ref, schema_version, imported_at; unique content/config identity; no credentials in URI |
| transaction | UUID, dataset_version_id, source_id, event_step or event_time, observed_at, amount NUMERIC(24,8) and currency nullable together, source_payload_hash; unique (dataset_version,source_id); event_step >=0; amount >=0 if supplied |
| graph_entity / graph_edge | Typed entity with source_id; edge UUID, source/target FKs, type, event_step/time, observed_at, source_ref; unique dataset/source edge key; no cross-dataset edges |
| feature_snapshot | Dataset/cutoff/transform hash, feature availability policy, artifact hash and URI; immutable |
| model_version | UUID, experiment_id, parent_version optional, model_kind, config/artifact/feature_schema hashes, status, created_at; artifact hash immutable |
| prediction | Transaction/model/snapshot IDs, probability [0,1], threshold [0,1], predicted_at, cutoff, idempotency key; unique (transaction,model,snapshot,policy_version); risk is not a label |
| explanation | Prediction/model IDs, method/version, source evidence IDs, result artifact hash and latency; no independent rescore |
| alert | Prediction ID, threshold_policy_version, severity and status; unique (prediction,threshold_policy_version); row_version for concurrent review |
| investigation / case_alert / case_note | Case title, assignee FK, state, row_version; unique case-alert pair; append-only notes with author and supersedes_id |
| feedback | Case/transaction IDs, reviewer, disposition enum illicit/licit/unknown, evidence reference, reviewed_at, label_available_at, supersedes_id; verified flag controlled by policy; availability cannot precede review in operational data |
| document_version / evidence | Versioned document hash, ACL scope, MIME, permitted storage URI; evidence kind, source ID/version, locator, excerpt hash and availability cutoff. Non-document evidence references versioned transaction/graph/explanation artifacts through resolver |
| report / claim / claim_evidence | Case, revision, generation config/hash, draft/reviewed status, reviewer/time; claim text/hash, supported/unsupported/contradicted/unverified status; citations to immutable evidence versions; reviewer decisions retained |
| drift_event | Model, detector/version, window start/end, signal_kind, score, threshold, verified label count, supporting artifact |
| adaptation_decision / budget_entry | Champion, action, reason, signal refs, label cutoff, estimated/actual seconds, policy version; atomic reservation ledger with reserved/consumed/released entries; unique reservation per decision |
| validation_run / deployment | Candidate, causal validation split hash, metrics/hash, gate_config_hash, pass/fail; deployment slot, champion version, generation counter, actor and rollback target; one current pointer per slot |
| experiment | Code SHA, config/data/split/env hashes, seed, hardware, raw metrics artifact, status and duration; no overwriting completed run results |
| job / outbox | UUID, type/schema_version, payload hash/ref, dedupe key, state, lease owner/expiry, attempt, deadline, result ref; unique dedupe key scoped by workspace and job type |
| audit_event / idempotency_record | Actor, object/version, action, UTC time, result, correlation ID; request key scoped to actor+workspace+method+route, body hash and response pointer; same key/different body -> conflict |

## Indexes and consistency

Index transaction(dataset_version,event_step,id) and (dataset_version,event_time,id); prediction(transaction_id,predicted_at), alerts(workspace,status,created_at,id), cases(workspace,assignee,state,id), feedback(label_available_at,id), jobs(state,lease_expires_at,created_at), graph edges(dataset,source_id) and (dataset,target_id), audit(workspace,created_at,id). Create only after query plans justify them; JSON indexes are not a substitute for explicit searchable columns.

Money currency is ISO-style uppercase code validated against the configured supported list; Elliptic has no assumed banking amount/currency and can leave these absent. Event-step datasets do not receive invented timestamps. Store wall-clock ingestion/review timestamps separately. Synthetic delayed labels use a simulation availability_step and simulation marker, distinct from operational review timestamps.

Use optimistic concurrency on reviewable resources: mutations require expected_version; mismatch -> 409. Feedback corrections append a superseding review; label adjudication determines the current truth. Audit records cannot be edited through ordinary application roles. Hard deletes require retention workflows that address derived projections and artifact references. Immutable audit policy still permits authorized privacy redaction with a separate redaction event.

Transactions commit domain writes and job/outbox row together. A worker may execute twice after failure; domain unique constraints and compare-and-swap transitions make externally visible writes idempotent. Exactly-once physical execution is not promised.
