# ADR 0002: Modular runtime and durable database jobs

Status: accepted design for implementation.

Context: a research monorepo needs reproducibility and a lightweight demonstration before distributed scale.

Decision: one domain codebase, separate API/worker processes, PostgreSQL authoritative full-mode storage, SQLite single-worker local mode, immutable artifact storage, rebuildable graph projection. Commit durable job/outbox entries with domain writes. No Redis/Kafka requirement initially. Review Next.js/API same-origin proxy integration in Phase 15/16.

Alternatives: synchronous training blocks requests; fire-and-forget tasks lose work on restart; microservices multiply failure/contract management; mandatory graph database makes small local experiments harder.

Consequences: SQLite/PostgreSQL parity tests and fencing are required. At-least-once execution requires idempotent outputs. Graph index lag must be exposed. Add services only after capacity evidence justifies them.
