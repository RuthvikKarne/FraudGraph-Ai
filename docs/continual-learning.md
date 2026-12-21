# Phase 8 delayed feedback and replay

`ml/continual_learning/replay.py` provides an availability-gated deterministic logistic online learner, bounded FIFO replay storage, immutable hashed checkpoint export/restore, and an accuracy-drop forgetting comparison. The learner receives only labeled `Example` records; caller supplies the label availability step. It refuses early labels, invalid labels, duplicate updates, malformed features and corrupt checkpoints. Batch receive filters already learned identities and applies at most the configured number of old replay examples per newly released label.

Run:

```powershell
python -m unittest tests.test_replay -v
```

This is a small reference learner for validating delayed-feedback contracts, not a continual GNN, benchmark result or financial prediction. Replay capacity defaults are configuration choices. Forgetting uses a supplied fixed evaluation set and threshold; it does not estimate statistical uncertainty or avoid selection bias. Checkpoint hashes detect accidental alteration, not malicious tampering or authenticity.

No future label enters an update before `available_step`. Unknown labels are never represented as `Example`. Full continual-learning experiments, multiple delay sweeps, drift stream results and catastrophic forgetting analysis require a fitted baseline/GNN, which remain blocked by missing PyPI access and unavailable Elliptic files.
