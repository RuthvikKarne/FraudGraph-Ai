# Research specification

Status: prospective protocol, no results. Primary contribution is selective adaptation; GraphRAG is secondary. Literature overlap prevents any novelty claim at this stage; see [literature-matrix.md](literature-matrix.md).

## Questions and hypotheses

RQ1: Under a fixed chronological stream and compute budget, does choosing no update, partial update or full retraining reduce update time while preserving average precision (AP) relative to full-update policies?

H1 candidate criterion: at least 20% lower cumulative update wall time and at most 0.02 absolute AP loss relative to drift-triggered full retraining, on paired runs. These are proposed decision margins, not expected or achieved improvements. Freeze them after validation-only feasibility work, before opening the final test stream. Report all tradeoffs even when the criterion fails.

RQ2: How do label delays affect detection, adaptation choices and forgetting? RQ3: Does graph evidence improve retrieval/citation quality over vector and hybrid retrieval under equal evidence/token budgets?

## Data and chronology

Primary: Elliptic transaction-node classification. Unknown labels remain masked. Secondary IEEE-CIS is optional and subject to access/terms; no cross-dataset equivalence is assumed. Synthetic account data tests application flows and controlled drift only; it does not establish benchmark performance.

Proposed Elliptic split: steps 1–29 train, 30–34 validation, 35–49 held-out sequential evaluation, subject to checking the actual dataset schema and per-window label counts in Phase 2. No shuffling across steps. Fit transforms on training only. Audit aggregate features for future neighborhood information; use an availability-verified feature subset, and report an explicit aggregate-feature ablation. Do not call all supplied features leakage-free merely because they are in the dataset.

Record event_time, observed_at, label_available_at and prediction_time. At each stream step: release labels whose availability precedes the decision; construct the observable graph; predict before updating on that step's labels; score stored predictions when labels arrive; decide adaptation using past available evidence only. With coarse timestamps, define a consistent tie order and use only completed previous snapshots for neighborhood statistics. Never invent within-step event order.

Label delays: 0, 1, 3 and 5 dataset steps, identical across policies. Zero delay still means predict-then-learn. A final evaluation drain may score late labels but must not retroactively train/predict earlier steps. Report unresolved labels and censoring. Synthetic fixed delay does not model real investigator selection bias.

## Models and controller

Compare logistic regression, random forest, XGBoost, GCN, GAT, GraphSAGE and one temporal snapshot model. TGN remains an alternative only if timestamp semantics justify it. A temporal state update is distinct from optimization/adaptation.

Controller state: drift signals, uncertainty, recent verified performance, available label count, budget remaining, estimated action costs and prior outcomes. Initial policy is a transparent deterministic rule table, calibrated on validation. No-update when evidence/budget is insufficient; partial-update when moderate degradation and feasible; full-update when severe degradation and feasible. Every no-update is recorded. Confidence, severity and label thresholds must be frozen in a run config, not hand-tuned on test outcomes.

Partial update freezes the backbone and updates an explicitly named head/layer subset; assert frozen tensors remain identical. Full retraining resets model weights/optimizer and trains on a declared historical/replay window. All policies see the same available data and hyperparameter search budget. Include cold-versus-warm-start sensitivity so gains cannot be attributed to unequal initialization.

Reserve estimated action cost before starting; enforce timeout/memory ceilings, release unused budget and record overruns. Separate detector, training, candidate evaluation and serving costs. Serving keeps the champion until an atomic promotion. Candidate promotion requires causal holdout checks, calibration and regression tolerances defined before final evaluation; test outcomes never choose a champion. Failed validation retains champion, logs reason and consumes actual spent budget.

## Experiment matrix

| Experiment | Controlled comparison | Outputs |
| --- | --- | --- |
| A | Tabular vs static vs temporal graphs; same splits/features where applicable | AP, trapezoidal PR-AUC separately, precision, recall, F1/F2, ROC-AUC, FPR, confusion matrices, inference latency |
| B | Static, periodic full, drift full, fixed partial, selective controller | Detection/cost frontier, update counts, decisions, rejected candidates |
| C | Identical streams with four delays | Performance by step, label coverage, adaptation delay, forgetting |
| D | Matched hardware and budgets | Wall/process time, peak RSS, GPU memory if used, updated/total parameters, deployment latency |
| E | Explanation methods | Deletion-based fidelity, perturbation stability, subgraph consistency, latency; causal claims excluded |
| F | Vector, hybrid, graph retrieval | Precision/Recall@K, MRR, nDCG, evidence coverage, latency against adjudicated relevance |
| G | Provider-independent generation | Correctness, faithfulness, citation validity, unsupported claims, abstention, latency/tokens and dated price-based cost |
| H | Single LLM, RAG, GraphRAG, controlled workflow, workflow plus verification | Same questions/evidence budget; task completion, quality, cost |
| I | Remove drift, replay, uncertainty, budget, partial updates, graph retrieval, verifier individually | Paired changes with all other settings held fixed |

Metric definitions: AP uses recall-weighted precision increments; PR-AUC uses trapezoidal interpolation and must be labeled separately. Undefined single-class window metrics return null plus reason. Thresholds and calibration are fitted on validation data only. Report pooled and per-window values plus support counts, not averages of undefined metrics.

Initial seeds: 17, 29, 43, 71, 101. Pair seeds and stream realizations across policies. Use temporal block bootstrap for stream-level uncertainty and report seed variation separately; do not treat correlated transactions as independent replications. Predefine block sizes on validation; Holm correction for multiple policy comparisons; show effect sizes and confidence intervals. Limited test windows constrain inference; broad generalization requires additional datasets.

## Retrieval evaluation and provenance

Create a versioned set of case questions, gold evidence IDs and answerability labels, independently reviewed by two humans with adjudicated disagreements. Split by case and time, preventing near-duplicate case leakage. Keep evaluation questions out of indexed training examples. Test authorization filters before retrieval and citation resolution. Citation existence alone is not entailment: check source support and contradictions, and report verifier false acceptance/rejection. RAGAS or LLM judges supplement human checks, never replace them.

Run manifest: run_id, UTC times, code SHA, dataset/feature/split hashes, seed, environment lock hash, hardware, policy/model config, budget, checkpoints, predictions, delayed labels, action logs and raw metrics. Tables/plots must be regenerated from these artifacts. No experiments have run in Phase 0.

## Threats to validity

Anonymized Bitcoin features limit investigator explanations and banking generalization. Dataset time steps are not precise event times. Real concept drift onset is not known; detection delay is measurable only on controlled shifts. Missing labels and delayed feedback cause selection bias. CPU runtime depends on load and threading; report repetitions and process/thread settings. Equalize tuning and training-data access. GraphRAG text claims do not prove financial wrongdoing. Small human evaluation sets and model-judge bias must be disclosed.
