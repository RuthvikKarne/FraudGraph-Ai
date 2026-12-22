# Phase 18 experiment readiness

**Input audit only. No experiment was run and no metrics were produced.**

Python: `3.11.0`; platform: `Windows-10-10.0.26300-SP0`.

| ID | Prespecified experiment | Status | Prerequisites |
|---|---|---|---|
| A | Tabular/static/temporal model comparison | blocked | real benchmark data, scikit-learn, XGBoost, PyTorch, PyTorch Geometric |
| B | Update policy and detection/cost frontier | blocked | trained baseline and graph models, chronological stream artifacts |
| C | Label delay and forgetting sweep | blocked | trained model predictions, chronological released-label stream |
| D | Matched compute and latency comparison | blocked | runnable model variants, declared benchmark hardware and repeated runs |
| E | Explanation fidelity and stability | blocked | trained model and prediction artifacts, held-out explanation evaluation set |
| F | Retrieval quality against human gold evidence | blocked | case-separated adjudicated question/evidence set, persistent or benchmark retrieval corpus |
| G | Provider generation quality and cost | blocked | configured provider, reviewed prompts and human-scored outputs |
| H | Assistant workflow comparison | blocked | configured provider and controlled workflow runtime, human-scored task set |
| I | Component ablations | blocked | completed runnable base pipeline, paired experiment artifacts for each ablation |

Observed package availability: `sklearn`=available, `xgboost`=available, `torch`=available, `torch_geometric`=missing.
Observed path presence: `raw_benchmark_data`=present, `model_artifacts`=present, `graph_model_artifacts`=present, `model_variant_artifacts`=absent, `uncertainty_artifacts`=absent, `adaptation_artifacts`=absent, `delay_sweep_artifacts`=absent, `explanation_evaluation_artifacts`=absent, `ablation_artifacts`=absent, `synthetic_smoke_artifacts`=present, `adjudicated_retrieval_set`=absent.

A readiness status is not scientific validation. Re-run this script after inputs are supplied; execute the registered protocol with immutable manifests, paired seeds, uncertainty estimates, and programmatic tables before reporting results.
