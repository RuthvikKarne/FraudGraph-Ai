# Phase 5 graph model status

PyTorch and PyTorch Geometric were checked and are absent. Network installation has repeatedly failed DNS. To keep graph model semantics testable, `ml/models/gnn.py` contains NumPy CPU reference forward operators for a two-layer normalized GCN, mean-neighbor GraphSAGE and single-head GAT, plus seeded weight initialization. This is not the requested trainable model stack and must not be described as trained or as a successful GNN fraud detector.

Run dependency-free operator tests:

```powershell
python -m unittest tests.test_gnn_reference -v
```

All three operators currently return raw logits for each graph node. GCN uses incoming directed edges and self-loops with symmetric normalization. GraphSAGE combines self features with incoming-neighbor mean and a linear node head. GAT applies incoming-neighbor attention including a self-message. These choices are reference definitions; compare against the eventual PyG implementation. They do not implement optimization, loss, class weighting, sampling, temporal batching, checkpointing, early stopping or calibrated probabilities.

Phase 5 acceptance still requires PyTorch/PyG CPU dependency resolution, integration tests against a known reference, reproducible chronological training of at least one model, graph-size profiling, and actual predictions before Phase 6. Compare GCN/GAT/GraphSAGE only on identical features, split and graph cutoff. No metrics or research results are reported here.
