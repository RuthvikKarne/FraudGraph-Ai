# Initial architecture proposal

Status: Phase 0 proposal; detailed C4, ER, API, sequence, lifecycle, threat and recovery designs belong to Phase 1.

```mermaid
flowchart TD
    U[Authorized investigator / analyst] --> W[Next.js web application]
    W --> A[FastAPI modular monolith]
    A --> T[Transaction and case modules]
    A --> I[Versioned inference / explanations]
    A --> R[Evidence retrieval and report workflow]
    T --> P[(PostgreSQL / local SQLite adapter)]
    I --> M[Immutable model artifacts]
    P --> J[Background job worker]
    J --> D[Drift and delayed feedback]
    D --> C[Budgeted adaptation controller]
    C --> V[Train and validate candidate]
    V --> H[Promotion gate / registry]
    H --> M
    R --> G[(Graph projection / optional Neo4j)]
    R --> E[Versioned documents and evidence]
    R --> L[Optional LLM provider]
    L --> Q[Claim verifier]
    Q --> U
```

Transaction ingestion validates dataset-specific contracts and records provenance. Inference references a model and observable feature snapshot. Drift and adaptation operate on immutable prediction/feedback streams. Investigation reads authorized evidence and writes case notes/review states through domain services. Generation receives a bounded evidence bundle and cannot perform financial or unrestricted database actions.

Proposed storage: PostgreSQL for users, cases, transactions, predictions, feedback, jobs, decisions and audit metadata; filesystem/object storage for versioned datasets and model artifacts; Neo4j as a rebuildable investigation projection; pgvector considered before adding a separate vector database. Redis is optional for later queues/cache. Persist durable job state independently of cache. Candidate training runs outside request handlers with bounded concurrency.

Lightweight mode: CPU models, local files, SQLite repository adapter, bounded in-process graph traversal, one worker and deterministic evidence rendering. PostgreSQL integration tests must detect SQLite semantic differences. Full mode adds PostgreSQL, Neo4j, tracking and observability. No paid LLM dependency; unavailable generation is visible.

Logical layout follows apps/web, apps/api, packages/contracts, ml, genai, research, data, infrastructure, scripts, tests and docs. Create directories when implementing their modules; empty placeholders do not prove completion.

Elliptic projection: Transaction -> FLOWS_TO -> Transaction, with time-step and dataset provenance. Demo projection: Account -> SENDS/RECEIVES -> Transaction with optional Merchant/Device associations. No identity inference between these schemas.

Initial sizing assumptions for design: 100,000 demo transactions, 1 KB serialized source each (~100 MB before indexes), 200,000 relationships and ten concurrent investigators. Storage for indexes, features, artifacts and audit history is additional. Proposed API target is in requirements.md. Training duration is unknown until baseline profiling. Start with one training worker, bounded neighborhood sampling and server pagination. Extract services only when measured queue contention, security isolation or independent scaling needs justify operational complexity.

Failure principles: transactional outbox for durable work; idempotent job keys; retries only for transient failures; poison jobs enter a visible failed state; rebuild graph indexes from authoritative data; atomic model pointer update; preserve champion on candidate failure. Phase 1 must specify retention, recovery objectives and executable restore procedures.
