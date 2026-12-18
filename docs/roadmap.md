# Development roadmap

Canonical numbering follows the detailed master prompt (0–22). Its earlier overview includes a separate engineering setup phase and shifted numbering; engineering foundations are folded into Phase 0/1 here. No phase is silently skipped. Stop after each phase for user instruction; Phases 0 and 1 planning/design are complete.

| Phase | Deliverable and exit gate | Indicative week |
| --- | --- | --- |
| 0 | Requirements/research/reference review, architecture proposal, compatibility plan and honest blockers recorded | 1 |
| 1 | Engineering setup and system design: C4 context/container/components, ER/graph schemas, API contracts, sequences, lifecycle/data flow, threat model, recovery and sizing ADRs | 2 |
| 2 | Versioned Elliptic pipeline/data card, deterministic demo, integrity and leakage tests | 2 |
| 3 | LR/RF/XGBoost actual runs, validation thresholds/calibration and reproducible reports | 3 |
| 4 | Dataset-specific graph construction, snapshot serialization and temporal tests | 4 |
| 5 | GCN/GAT/GraphSAGE comparison; at least one reproducibly trains and predicts before proceeding | 5 |
| 6 | Time-aware model/state and chronological evaluation compared with static models | 6 |
| 7 | Drift signals with provenance; controlled drift detection and false-alarm checks | 7 |
| 8 | Delayed labels, replay and forgetting tests with availability-time enforcement | 8 |
| 9 | No/partial/full controller, measured budgets and candidate rejection/promotion tests | 9 |
| 10 | Linked explanations with fidelity/stability measurements | 10 |
| 11 | Knowledge graph, traceable documents and bounded authorized queries | 11 |
| 12 | Vector/hybrid/graph retrieval with gold evidence evaluation | 11–12 |
| 13 | Provider-independent assistant, structured cited reports, honest unavailable/abstention states | 12 |
| 14 | Bounded LangGraph investigation, deterministic tools, verifier and review gate | 13 |
| 15 | Versioned FastAPI, authentication/authorization, real jobs and OpenAPI | 13 |
| 16 | All specified UI surfaces using real APIs, accessibility and responsive browser validation | 14 |
| 17 | Security/privacy controls, injection tests, retention and audit validation | 15 |
| 18 | Executed experiments A–I with uncertainty and programmatic tables | 15 |
| 19 | Critical end-to-end, integration, security and leakage suite passes | 15–16 |
| 20 | Reproducible containers/CI, migrations, monitoring, documented restore | 16 |
| 21 | Honest README, screenshots, run commands, contribution/security docs, model/data cards, license decision | 16 |
| 22 | Manuscript derived only from actual experiment artifacts and verified references | After results |

Weeks are aspirational allocations, not guaranteed dates. Tests accompany each phase; Phase 19 consolidates release testing. The detailed sequence places APIs after ML work, so earlier modules expose typed Python interfaces until API integration. The frontend is not a substitute for functional research modules.

Milestones: M0 planning handoff; M1 designed/validated data foundation (1–2); M2 reproducible predictive pipeline (3–6); M3 selective adaptation (7–10); M4 evidence-grounded investigation (11–14); M5 integrated product (15–17); M6 measured and reproducible release (18–21); M7 research manuscript (22).
