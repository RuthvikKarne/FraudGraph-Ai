# Dependency compatibility plan

Phase 0 does not install application dependencies or claim a working lockfile. Exact release pins will follow dependency resolution and smoke tests for each phase. Upstream commit snapshots in the skills registry are review references, not package versions.

| Layer | Candidate baseline | Verification and decision gate |
| --- | --- | --- |
| Python | 3.11 family, observed 3.11.0 | Select a supported patched runtime; verify wheels on Windows and Linux; do not silently upgrade global Python |
| API | FastAPI, Pydantic, SQLAlchemy, Alembic | Resolve mutually compatible releases; validate request serialization and migration on SQLite/PostgreSQL |
| Tabular ML | NumPy, Pandas, scikit-learn, XGBoost | Match binary ABI/wheels; train/save/load tiny fixture; fix thread count and seeds |
| Graph ML | CPU PyTorch + PyG | PyG reviewed README supports Python 3.10–3.14; check selected release and torch wheel pairing, scatter/sampling requirements and CPU forward/backward |
| Drift | River | Reviewed README requires Python >=3.11; verify detector semantics against controlled sequences |
| Continual learning | Small explicit replay buffer first; Avalanche optional | Avoid adding full framework before proving need; verify torch compatibility if adopted |
| Frontend | Next.js, React, TypeScript, Tailwind, shadcn/ui | Observed Node 26.13.0/npm 11.20.0; check chosen Next engine and React peers; use supported runtime rather than assume observed version works |
| UI data | TanStack Query/Table, Zod, Recharts, Cytoscape.js | Verify React peers, SSR/client boundaries, schema generation and graph interaction; avoid duplicate Tremor/Recharts stacks |
| GenAI | Provider adapter, Sentence Transformers, LangGraph, optional Neo4j GraphRAG/RAGAS | Keep extras isolated from inference; resolve Pydantic/torch/provider conflicts; network-free unavailable-provider path |
| Storage | PostgreSQL + optional pgvector, Neo4j projection, Redis optional | Pin server and client separately; check migrations, vector dimension/index semantics and licenses; defer Qdrant unless justified |
| Ops | Docker Compose, MLflow, OpenTelemetry, Prometheus, Grafana | Docker engine currently unavailable; containers and monitoring are later optional profiles with resource limits |

Create separate dependency groups for API, ML, GenAI, tests and development. Resolve in a clean virtual environment, record resolver/tool version, generate exact locks with hashes where supported, run pip check/import/serialization smoke tests, then store successful commands and platform matrix. Frontend uses one package manager and committed lockfile with reproducible install. CI repeats installs on declared platforms; unsupported environments are documented. Re-resolve only through reviewed dependency updates.

Reference findings: FastAPI template is React/Vite/SQLModel, so use design patterns without copying its scaffold into Next.js/SQLAlchemy. Made-With-ML recommends Python 3.10 in its tutorial; do not transplant its environment. TGN and CARE-GNN are older research implementations requiring a port review. Microsoft GraphRAG reports maintenance mode and potentially expensive indexing. Neo4j GraphRAG README lists Python 3.10–3.14 but experimental namespace stability is not guaranteed. No claim of full-stack compatibility has been made.
