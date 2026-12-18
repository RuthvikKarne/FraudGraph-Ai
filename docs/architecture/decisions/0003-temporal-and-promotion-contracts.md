# ADR 0003: Explicit availability and guarded model promotion

Status: accepted design for implementation.

Decision: distinguish step/instant event coordinates, observation time and label release. Predictions reference immutable model and snapshot versions. Snapshot models are the initial temporal candidate for Elliptic; event-TGN remains conditional on data granularity. Candidate validation uses past available data, not final-test outcomes. Serving pointer changes require passed validation and optimistic concurrency against champion/generation. Research simulations may automate a predeclared gate; operational promotions require authorized approval.

Alternatives: random time splits introduce leakage; fake event timestamps misrepresent data; in-place model updates destroy reproducibility; unconditional promotion risks regression.

Consequences: store more manifests and checkpoint state. Frozen-head partial updates must be tested at tensor level. Simulated label delays are explicitly labeled. Failed candidates still consume measured compute budgets.
