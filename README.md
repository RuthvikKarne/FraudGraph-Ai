# FraudGraph AI

Resource-Aware Temporal Graph Learning and GraphRAG for Adaptive Financial Fraud Detection and Investigation.

**Status: Phase 2 dataset tooling available.** Deterministic synthetic data and a tested preparation pipeline accompany the architecture and API design. Full Elliptic validation awaits source files and license review. There is no runnable application, trained model or benchmark result yet.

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
- [Engineering standards](docs/engineering-standards.md)
- [Skills and references](docs/skills-registry.md)
- [Third-party license review](docs/third-party-licenses.md)
- [Dependency plan](docs/dependency-compatibility.md)
- [Environment](docs/environment.md)
- [Roadmap](docs/roadmap.md)
- [Progress](PROJECT_STATUS.md), [tasks](TASKS.md), [decisions](DECISIONS.md), [validation](TEST_REPORT.md)

Design validation (Python standard library only):

```powershell
python scripts/validate_docs.py
python -m unittest discover -s tests -v
```

Application setup commands will be added when implemented and exercised. Elliptic benchmark data and synthetic account demonstrations will use separate schemas. Raw/restricted datasets and secrets must not be committed. Project distribution license remains undecided; third-party review does not grant rights to this project's code.
