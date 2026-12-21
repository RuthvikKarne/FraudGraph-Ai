# Phase 3 baseline models

This module trains Logistic Regression, Random Forest and XGBoost on CPU. Synthetic runs establish pipeline functionality only, not fraud detection quality. Full Elliptic validation remains an open Phase 2 gate; the user requested continuing Phase 3 tooling while that gate remains documented.

## Setup and execution

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-baselines.txt
.\.venv\Scripts\python -m pip check
.\.venv\Scripts\python -m ml.baselines.train --data data/synthetic/v1 --output artifacts/baseline-demo-1
.\.venv\Scripts\python -m unittest discover -s tests -v
```

Use a new output directory for every run. requirements-baselines.txt pins all six runtime packages for the tested CPU environment; it is not a cross-platform hash lock. No global packages are changed. CI needs these dependencies for the ML tests; tests explicitly skip when missing.

## Protocol

At step 29, the base estimator fits labeled rows from steps <=20, then sigmoid calibration fits on distinct historical rows >20 whose labels are released by 29 (through step26 with a three-step delay). The preprocessing transform was fitted on the training-prefix observations through29, available when these models are built; it never sees validation/test features. This is a frozen post-training evaluation, not an online prediction claim for steps1–29. Calibration is optional when both classes are not present, and its status is recorded.

At step34, select a threshold maximizing F2 using only validation labels released by34, breaking ties toward the highest threshold. If fewer than two classes are available, record a fixed0.5 fallback. The final frozen model scores test observations; delayed test labels are drained through step52 only for evaluation. No final-test hyperparameter search or model winner selection occurs. All three prespecified models are reported. Unknown labels are excluded.

Outputs: JSON report with package/platform/code/source/data hashes, seed, parameters, class support, calibration status, threshold, AP, trapezoidal PR-AUC, ROC-AUC, precision/recall/F1/F2, FPR, confusion matrix, Brier score and wall times; per-model labeled test prediction files; generated Markdown comparison; serialized models with transform/threshold. Code SHA identifies the repository base at execution; training_source_sha256 identifies the actual working file when uncommitted.

Timing is one warmed batch measurement, divided by row count, not independent single-request latency or an SLA. Brier score combines calibration and discrimination. Undefined single-class ranking metrics are null with a reason; precision/recall/F-scores use explicit zero-division=0. Tiny synthetic positive counts prevent statistical conclusions. Multi-seed confidence intervals and tuning studies belong to research evaluation.

Local run directories provide lightweight experiment tracking; MLflow integration is deferred. Joblib uses executable pickle serialization: load only trusted locally produced artifacts. The training run reloads its own artifacts and verifies predictions; never load user-supplied joblib files. Models expect the recorded preprocessed feature order; bundled transforms are for future inference integration, not a deployed API.

Sources: [scikit-learn calibration](https://scikit-learn.org/stable/modules/calibration.html), [XGBoost Python API](https://xgboost.readthedocs.io/en/stable/python/python_api.html). Installed versions are pinned separately from these moving documentation URLs. Package license metadata/notices must be retained on redistribution; no library source is vendored.
