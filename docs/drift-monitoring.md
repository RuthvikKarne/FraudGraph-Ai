# Phase 7 drift monitoring

The standard-library monitor implements Population Stability Index (PSI) for numeric feature and prediction distributions, a bounded ADWIN-style mean-change detector, Page-Hinkley on binary error streams, and structured events with method, score, window, severity, affected features, supporting counts and evidence. Features and predictions are monitored without labels; their events are explicitly covariate/prediction shifts.

Only errors computed from labels already released for stored predictions produce `verified_performance` events. The event exposes label/error counts and time window. Unlabeled feature or score changes never set `concept_drift_confirmed`. Even verified errors are observed model degradation, not causal proof of concept drift; evaluation bias and changing case selection remain possible.

Run:

```powershell
python -m unittest tests.test_drift -v
```

The ADWIN-style reference uses a two-window Hoeffding mean bound with a configured delta and minimum segment. It is not a vendored River implementation and its statistical behavior requires broader calibration. PSI uses reference quantile cut points, fixed bins and epsilon smoothing; thresholds depend on sample size and are provisional. Page-Hinkley currently monitors error increases only. Test on controlled synthetic streams before research use; no real stream or model monitoring ran because no trained model is available.
