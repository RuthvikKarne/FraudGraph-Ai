# Sequences, lifecycle and data flow

## Ingest and score

```mermaid
sequenceDiagram
    actor Operator
    participant API
    participant DB
    participant Worker
    participant Model
    Operator->>API: Ingest batch + idempotency key
    API->>API: Authenticate, authorize, validate envelope
    API->>DB: Commit ingestion job + audit + request hash
    API-->>Operator: 202 job ID
    Worker->>DB: Lease job
    Worker->>Worker: Validate all rows and observable snapshot
    Worker->>DB: Atomic batch records + scoring outbox
    Worker->>Model: Score with pinned champion/snapshot
    Model-->>Worker: Risk and provenance
    Worker->>DB: Predictions + alerts + completion
    Operator->>API: Read authorized results
```

Request-envelope validation occurs synchronously; row/domain validation may fail the asynchronous job. Initial batch maximum is 1,000 rows and 5 MB. Batch ingestion is all-or-nothing; full datasets use a separate offline adapter with versioned manifests. Retry resumes from durable stages, not from an untracked partial batch.

## Adaptation and promotion

```mermaid
sequenceDiagram
    participant Stream
    participant Policy
    participant DB
    participant Trainer
    participant Gate
    Stream->>Policy: Drift + released labels + current champion
    Policy->>DB: Atomically reserve budget / record decision
    alt No eligible update
        Policy->>DB: Record no-update reason
    else Partial or full
        Policy->>Trainer: Job with cutoff, policy and frozen config
        Trainer->>Trainer: Train isolated candidate
        Trainer->>Gate: Artifact + causal validation manifest
        Gate->>DB: Record metrics and gate result
        alt Passed and expected champion unchanged
            Gate->>DB: Compare-and-swap champion + audit
        else Failed or stale
            Gate->>DB: Retain champion; record rejection
        end
        Trainer->>DB: Settle measured budget and job result
    end
```

An engineer may request promotion but cannot bypass recorded validation. Production-style promotion requires explicit authorized human approval; isolated research replay may use a predeclared automatic gate. Artifact signature/hash and feature schema compatibility are checked at load. A stale candidate requires reevaluation against the new champion, not forced promotion.

## Investigation report

```mermaid
sequenceDiagram
    actor Investigator
    participant API
    participant Workflow
    participant Evidence
    participant LLM
    participant Verifier
    Investigator->>API: Analyze assigned case
    API->>Workflow: Bounded job, actor scope and cutoff
    Workflow->>Evidence: Authorized retrieval
    Evidence-->>Workflow: Versioned bundle with source locators
    alt Provider available
        Workflow->>LLM: Minimal bundle + structured-output contract
        LLM-->>Workflow: Draft claims and evidence IDs
        Workflow->>Verifier: Validate schema and support
        Verifier-->>API: Draft with claim statuses and missing evidence
    else Provider unavailable
        Workflow-->>API: Unavailable status + deterministic evidence view
    end
    API-->>Investigator: Draft requiring review
    Investigator->>API: Review disposition + expected version
```

Workflow limits initially: 12 steps, 60 seconds total, two transient retries within deadline, one generation job per case revision, 12,000 input tokens and 2,000 output tokens. Record actual token usage and stop reasons. Provider SDK retries must count against the same budget. No external side-effect tool is available.

## Model lifecycle

```mermaid
stateDiagram-v2
    [*] --> Registered
    Registered --> Training
    Training --> Failed: timeout / invalid data / resource limit
    Training --> Candidate: immutable artifact
    Candidate --> Validating
    Validating --> Rejected: quality or compatibility gate fails
    Validating --> Approved: gates pass
    Approved --> Serving: authorized compare-and-swap
    Serving --> Retired: replacement
    Serving --> Quarantined: corruption / incident
    Retired --> Serving: validated rollback
    Approved --> Rejected: stale baseline / revoked approval
```

Deployment is a separate pointer/history; model artifact identity never changes with lifecycle status. Rollback does not undo previously recorded predictions. Temporal hidden state is checkpointed with model version and stream offset; restore must match both, or rebuild state from an authorized replay prefix.

## Data flow and trust boundaries

```mermaid
flowchart LR
    Raw[Untrusted licensed input] --> V[Schema / integrity validation]
    V --> Source[(Immutable source manifest)]
    Source --> Cut[Availability cutoff filter]
    Cut --> Feature[Training-only transform]
    Feature --> Snapshot[(Feature / graph snapshot)]
    Snapshot --> Predict[Predict before learning]
    Predict --> Events[(Prediction history)]
    Human[Verified human feedback] --> Release[Label availability queue]
    Release --> Monitor[Drift / causal evaluation]
    Events --> Monitor
    Monitor --> Adapt[Budgeted adaptation]
    Source --> Retrieval[Authorized evidence retrieval]
    Retrieval --> Draft[Optional LLM draft]
    Draft --> Verify[Support and citation verification]
    Verify --> Review[Human review]
```

Evaluation labels may score stored predictions after release but never rewrite them. Dataset configuration and run manifests fix the event order. Infrastructure observation time does not substitute for benchmark event steps.
