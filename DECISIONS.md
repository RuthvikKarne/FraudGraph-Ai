# Decisions

| ID | Decision | Status / rationale |
| --- | --- | --- |
| D-01 | Follow detailed Phase 0–22 numbering | Accepted planning convention; resolves source roadmap mismatch |
| D-02 | Modular monolith with worker boundary | Proposed; [ADR 0001](docs/architecture/decisions/0001-phase-zero-foundation.md) |
| D-03 | CPU-first local mode | Proposed based on observed GT 710 2 GB and unavailable Docker engine |
| D-04 | Elliptic nodes remain transactions | Required dataset semantics |
| D-05 | Snapshot temporal model first | Proposed; verify time granularity before selecting implementation |
| D-06 | No novelty or benchmark claims | Required until related work and actual experiments support them |
| D-07 | No external skills installed | No specific external skill approved; review before adoption |
| D-08 | Dependency pins after compatibility checks | Plan only in Phase 0; do not invent a tested lockfile |
| D-09 | Database-backed durable jobs, no required broker | Accepted design; [ADR 0002](docs/architecture/decisions/0002-runtime-and-storage.md) |
| D-10 | Explicit temporal coordinates and guarded promotion | Accepted design; [ADR 0003](docs/architecture/decisions/0003-temporal-and-promotion-contracts.md) |
| D-11 | Scoped server sessions and evidence-first reports | Accepted design; [ADR 0004](docs/architecture/decisions/0004-auth-and-evidence.md) |
| D-12 | Keep the initial API an explicitly limited research demo | Accepted for Phase 15 implementation; no auth, durable jobs or real records until persistence and security gates are implemented and validated |
| D-13 | Treat provider output and retrieved text as untrusted and retain human review | Accepted for Phase 17 demo; schema/size constraints and prompt delimiters reduce ambiguity but do not replace tool isolation or adversarial tests |
| D-14 | Support optional Gemini and Groq through bounded server-side REST adapters | Accepted for the research demo; keys are server-only, one provider is selected by environment, and calls remain disabled by default |

Phase 1 adopts D-02 through D-05 for implementation, subject to dataset validation. Operational model promotion requires authorized human approval; research replay can automate a predeclared causal gate. No operational controls are implemented yet.

Phase 2: use standard-library CPU preparation, reject ambiguous schema/duplicates, preserve unknown labels, exclude Elliptic neighbor aggregates, and fit imputation/scaling only on the training prefix. Real-dataset execution is an explicit open gate. User authorized pushing every phase.
