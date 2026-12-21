# Phase 10 explanation status

`ml/explainability/linear.py` computes exact additive feature contributions for a linear logit model against an explicit baseline, ranks top absolute contributions and reports the resulting probability and limitations. A perturbation helper replaces top features with baseline values and measures score change. This is a contract reference only: no trained baseline is available, so no application explanation was generated.

The linear decomposition is faithful to that exact logit calculation, but perturbation score change is not itself a causal effect or complete fidelity/stability study. Baseline choice changes contribution values. Feature identifiers and order must come from an immutable model feature schema; never attach a contribution to a differently ordered vector. Explanations must reference the same model version, prediction and feature snapshot as the risk score.

Run `python -m unittest tests.test_explainability -v`. GNN subgraph explanations, fidelity curves, stability tests over trained models and latency profiling remain blocked on model dependencies and Phase 5 training.
