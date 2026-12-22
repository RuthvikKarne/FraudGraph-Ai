# Model card

## Current model status

**No trained model is included or served.** Logistic regression, random forest and XGBoost were trained on the user-supplied Elliptic data with the current chronological baseline protocol. The local run and weights are ignored under `artifacts/elliptic-baseline-run-1/`. A separate synthetic smoke run is under `artifacts/synthetic-baseline-run-1/`. No GNN was trained. The app does not serve model predictions. Do not treat this initial baseline run as a validated detector or a reproduction of all proposal experiments.

## Intended use under investigation

Research into chronological transaction classification and selective adaptation under delayed labels, plus human-reviewed evidence organization. Synthetic fixtures test software contracts only. Predictions, when a real model is eventually validated, must be presented as risk estimates and never proof of fraud or an automatic basis for financial action.

## Out of scope

Production banking decisions, customer-level adverse action, identity resolution, account blocking, law-enforcement conclusions, or claims of performance on real institutions. Elliptic transaction identifiers must not be described as bank accounts.

## Evaluation and limitations

Initial Elliptic baseline results are stored only in the local ignored run report. The test partition contains 16,670 labeled rows, including 1,083 positives. The run report contains thresholded and ranking metrics for each baseline. These are one run on this dataset and protocol, not evidence of performance on other datasets or deployment. The registered A–I experiments remain blocked; see [experiment readiness](experiment-readiness.md). Unknown labels are not negative. Dataset time steps are coarse and do not provide within-step event ordering. Anonymized features restrict interpretation. Any future model card update must include actual artifact hash, training data/split versions, feature availability assumptions, calibration, subgroup/support limits, uncertainty and executed commands.

## Human oversight and risks

Any future risk output requires a human review path, accessible uncertainty/limitations, evidence provenance and a way to contest or correct data. Never expose unsupported explanations as facts. Current API does not serve predictions and current UI does not score transactions.
