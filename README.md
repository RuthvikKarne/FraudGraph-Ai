# FraudGraph AI

Resource-Aware Temporal Graph Learning and GraphRAG for Adaptive Financial Fraud Detection and Investigation.

**Status: Research prototype, Phases 0–20 attempted with open gates.** The repository includes synthetic data tooling, research reference modules, a minimal FastAPI boundary and static workspace UI. The API has no authentication, durable jobs, database or populated model/alert records. CI/container definitions are unverified. Full Elliptic validation and trained model artifacts are absent; no benchmark result is claimed.

The project will investigate selective no/partial/full model adaptation under drift and delayed labels, and support human financial investigations with traceable graph evidence. Risk predictions will not be treated as proof of fraud.

- [Product requirements](docs/PRD.md)
- [Requirements and acceptance criteria](docs/requirements.md)
- [Research specification](docs/research-specification.md)
- [Literature matrix](docs/literature-matrix.md)
- [Architecture proposal](docs/architecture/proposal.md)
- [Detailed architecture and API design](docs/architecture/README.md)
- [Dataset preparation and data cards](docs/datasets.md)
- [Graph construction](docs/graphs.md)
- [Baseline models](docs/baselines.md)
- [Graph model status](docs/gnn-models.md)
- [Temporal model status](docs/temporal-models.md)
- [Drift monitoring](docs/drift-monitoring.md)
- [Delayed feedback and replay](docs/continual-learning.md)
- [Adaptation controller](docs/adaptation.md)
- [Explainability status](docs/explainability.md)
- [Evidence graph](docs/evidence-graph.md)
- [Retrieval evaluation](docs/retrieval-evaluation.md)
- [Assistant and reports](docs/assistant-reports.md)
- [Controlled agent workflow](docs/agent-workflow.md)
- [Experiment readiness audit](docs/experiment-readiness.md)
- [Critical release gate matrix](docs/phase19-release-gates.md)
- [Runtime and CI status](docs/phase20-runtime.md)
- [Manuscript readiness](docs/phase22-manuscript-readiness.md)
- [Graphs page](apps/web/graphs.html), [sign-in preview](apps/web/signin.html), [sign-up preview](apps/web/signup.html)
- [Dynamic graph demo and research gates](docs/dynamic-graph-demo.md)
- [Additional dataset candidates and access gates](docs/additional-datasets.md)
- [Local configuration and `.env`](docs/configuration.md)
- [Web research workspace](apps/web/index.html)
- [Investigations page](apps/web/investigations.html), [model registry page](apps/web/models.html), [research page](apps/web/research.html)
- [Engineering standards](docs/engineering-standards.md)
- [Skills and references](docs/skills-registry.md)
- [Third-party license review](docs/third-party-licenses.md)
- [Dependency plan](docs/dependency-compatibility.md)
- [Environment](docs/environment.md)
- [Roadmap](docs/roadmap.md)
- [Progress](PROJECT_STATUS.md), [tasks](TASKS.md), [decisions](DECISIONS.md), [validation](TEST_REPORT.md)

## Run the available checks

Python 3.11 is the development target. For the complete pinned CI dependency set, use an isolated environment:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-ci.txt
.\.venv\Scripts\python -m pip check
```

Run local documentation and test checks:

```powershell
python scripts/validate_docs.py
python -m unittest discover -s tests -v
```

The pinned CI requirements have been installed into `.venv`, `pip check` passes, and all 77 local tests pass. PyTorch/PyG are still unavailable, so no trainable GNN exists. The synthetic tabular baseline smoke run is not benchmark evidence. The Docker image has not been built. No screenshots are provided because browser validation has not occurred.

To repeat the **synthetic smoke run** (not the proposal benchmark), use a new output directory each time:

```powershell
.venv\Scripts\python.exe -m ml.baselines.train --data data/synthetic/v1 --output artifacts/synthetic-baseline-run-2
```

This trains logistic regression, random forest and XGBoost on generated records. Do not interpret its metrics as real fraud performance.

Elliptic benchmark data and synthetic account demonstrations use separate schemas. Raw/restricted datasets and secrets must not be committed. Project distribution license remains undecided; third-party review does not grant rights to this project's code. See [data card](docs/data-card.md), [model card](docs/model-card.md), [contribution guide](CONTRIBUTING.md), and [security policy](SECURITY.md).

### Local web demo

From the repo root, run `.venv\Scripts\python.exe -m uvicorn apps.api.main:app --host 127.0.0.1 --port 8002` in one terminal and `.venv\Scripts\python.exe -m http.server 5174 --bind 127.0.0.1` in another. Open `http://127.0.0.1:5174/apps/web/graphs.html?api=http://127.0.0.1:8002`. The Graphs page includes an API-backed temporal synthetic transaction network, not train/validation/test charts or trained predictions. The API returns empty model/alert lists. Optional assistant calls can use Gemini or Groq through a local `.env`; see [configuration](docs/configuration.md) and open `apps/web/assistant.html`. The interface is an unvalidated research demo, not a case-management or risk-scoring product. Browser and screen-reader validation have not been completed.
