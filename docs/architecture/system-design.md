# System design

## C4 level 1: system context

```mermaid
flowchart LR
    Investigator[Person: Investigator / analyst] -->|Investigate and review| Product[System: FraudGraph AI]
    Researcher[Person: Researcher / ML engineer] -->|Evaluate and manage models| Product
    Admin[Person: Administrator] -->|Access and configuration| Product
    Datasets[External: permitted datasets] -->|Versioned import| Product
    Product -->|Minimal authorized evidence only| Provider[External: optional LLM provider]
    Product -->|Human-reviewed exports| Export[External: report recipient chosen by human]
```

No bank execution or regulatory filing interface is exposed. Risk signals support human judgment. Researchers use deidentified data; investigators see only their authorized cases and dataset scope.

## C4 level 2: containers

```mermaid
flowchart TB
    Browser[Browser: investigator UI] -->|HTTPS same origin| Web[Next.js: UI and API proxy]
    Web -->|Authenticated requests| API[FastAPI: domain modules]
    API --> SQL[(PostgreSQL: authoritative records)]
    API --> Store[(Files / object storage: immutable artifacts)]
    API --> Graph[(Neo4j: rebuildable projection)]
    Worker[Python worker: bounded jobs] -->|Lease and complete jobs| SQL
    Worker --> Store
    Worker --> Graph
    Worker --> LLM[Optional LLM provider]
    Worker --> Tracking[Optional MLflow: experiment tracking]
    API --> Obs[Telemetry collector / metrics]
    Worker --> Obs
```

Initial deployment is one domain codebase with API and worker process entry points. Next.js serves UI and proxies `/api` on the same origin. Browser credentials are never exposed to a separate frontend script store. Database, artifacts and optional graph provider are not publicly reachable.

Lightweight profile substitutes SQLite for PostgreSQL and bounded in-process adjacency queries for Neo4j. One worker leases SQLite jobs via a serialized transaction. Full mode uses PostgreSQL row locking. Redis, Kafka and Qdrant are deferred; PostgreSQL polling is sufficient until measured queue pressure says otherwise. GraphRAG denotes evidence traversal plus retrieval, not mandatory use of Microsoft's entire pipeline.

## C4 level 3: API and worker components

```mermaid
flowchart TD
    HTTP[HTTP adapters / validation] --> Auth[Identity and access policy]
    Auth --> Ingest[Ingestion service]
    Auth --> Predict[Prediction service]
    Auth --> Case[Investigation service]
    Auth --> Query[Evidence query service]
    Auth --> Registry[Registry service]
    Ingest --> UOW[Unit of work / repositories]
    Predict --> Features[Observable feature snapshot]
    Predict --> Model[Immutable model loader]
    Case --> UOW
    Query --> ACL[Scope filter and source resolver]
    Registry --> UOW
    UOW --> Outbox[Durable jobs / outbox]
    Outbox --> Lease[Worker lease dispatcher]
    Lease --> Drift[Drift / delayed feedback]
    Lease --> Train[Adaptation and training]
    Lease --> Report[Retrieve / draft / verify]
    Train --> Validate[Candidate evaluation gate]
    Validate --> Registry
    Report --> Case
```

## Module ownership and interfaces

| Module | Owns | Inputs / outputs | Forbidden coupling |
| --- | --- | --- | --- |
| Ingestion | Import manifests, observations, source IDs | Validated dataset adapter batches -> stored transactions and jobs | Does not infer fraud or rewrite labels |
| Features/graphs | Availability-filtered snapshots | Dataset version + cutoff -> immutable manifest/hash | Cannot use future edges or fit test transforms |
| Inference | Prediction events | Snapshot + model -> calibrated risk with provenance | Never trains or silently switches model mid-batch |
| Training | Candidate artifacts | Frozen run config + eligible labels -> artifact and metrics | Cannot set serving champion directly |
| Drift | Window statistics/events | Prediction stream and released labels -> qualified signals | Unlabeled shift is not proof of concept drift |
| Adaptation | Decisions and budget ledger | Signals + available labels + costs -> action/job | Cannot exceed reservations or use final-test tuning |
| Registry | Versions, validation and deployment pointer | Approved evaluation -> compare-and-swap promotion | No mutable overwrite of artifacts |
| Investigation | Cases, alerts, notes, review states | Authorized commands -> versioned case events | Cannot manufacture verified labels from scores |
| Evidence/GenAI | Retrieval bundles, claims, report drafts | Case scope + cutoff -> verified cited draft or abstention | No unrestricted SQL, shell, financial actions or arbitrary URL fetch |
| Feedback | Review events and label release | Human attribution + evidence -> append-only feedback | Conflicting reviews require adjudication, not last-writer-wins |

Python interfaces return domain records, not ORM objects. API adapters map these to OpenAPI schemas; frontend types will be generated when the client exists. IDs are opaque UUIDs except dataset source IDs, which are strings namespaced by dataset version. Internal events carry event_id, event_type, schema_version, aggregate_id, occurred_at, observed_at, correlation_id and payload hash; consumers deduplicate by event_id.

Unit of work commits source changes, audit metadata and job/outbox entries atomically. CPU-heavy operations execute in workers. Read handlers have bounded pagination and graph expansion. There is no cross-store distributed transaction: graph/vector projections expose watermark lag and can be rebuilt. Requesting a newer cutoff than a projection supports returns a stale-index error or an authoritative bounded fallback, never silently incomplete evidence.

## Engineering setup boundary

Phase 1 adds contract generation, local contract checks and CI for documentation/contracts using the Python standard library. No framework dependency is needed yet. Later dependency installation follows the [compatibility plan](../dependency-compatibility.md); direct API/ML/frontend dependencies remain deferred to their phases. New modules will follow apps, ml, genai and infrastructure layout once implemented.
