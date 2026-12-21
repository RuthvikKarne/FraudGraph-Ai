# Phase 6 temporal learning status

`ml/models/temporal.py` implements a dependency-free causal evaluation state machine. It advances in strictly increasing integer steps, constructs a snapshot containing only nodes observed by that step and edges whose endpoints are visible, scores the current step before releasing labels, and makes labels available only at their configured release step. Predictions carry model version and release metadata. Checkpoints include dataset/model identity and a SHA-256 integrity field and reject altered or mismatched resumes.

```powershell
python -m unittest tests.test_temporal -v
```

This is orchestration and leakage control, not a learned temporal graph model. The score callback can be deterministic test logic; its output is not a model result. There is no node memory encoder, temporal embedding, optimizer, calibration, experiment comparison or prediction report. Elliptic steps are coarse snapshots, not event timestamps; this code does not invent within-step order. The cutoff graph treats an edge as available when both endpoints are observed.

Phase 6 model acceptance remains blocked on PyTorch/PyG installation and successful training. Once available, compare static GCN/GAT/GraphSAGE with a snapshot temporal model using identical feature policy and chronological splits; choose an event-based TGN only if the data supports event timing. Phase 3 baselines and Phase 5 trainable GNN gates are also still open.
