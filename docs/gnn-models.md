# Phase 5 graph model status

PyTorch and PyTorch Geometric were checked and are absent. Network installation has repeatedly failed DNS. To keep graph model semantics testable, `ml/models/gnn.py` contains NumPy CPU reference forward operators for a two-layer normalized GCN, mean-neighbor GraphSAGE and single-head GAT, plus seeded weight initialization. This is not the requested trainable model stack and must not be described as trained or as a successful GNN fraud detector.

Run dependency-free operator tests:

```powershell
python -m unittest tests.test_gnn_reference -v
```

All three operators currently return raw logits for each graph node. GCN uses incoming directed edges and self-loops with symmetric normalization. GraphSAGE combines self features with incoming-neighbor mean and a linear node head. GAT applies incoming-neighbor attention including a self-message. These choices are reference definitions; compare against the eventual PyG implementation. They do not implement optimization, loss, class weighting, sampling, temporal batching, checkpointing, early stopping or calibrated probabilities.

## Trainable CPU GCN follow-up

Installed PyTorch `2.7.0+cpu` into the local `.venv` and added `ml/models/train_gcn.py`. It trains a two-layer sparse GCN on the step-20 snapshot, using only labels whose simulated availability is at or before step 20. It then predicts validation/test nodes on each node's own event-step snapshot. The classification threshold is selected from released validation labels only. This prevents future nodes/edges from entering an earlier score, subject to the dataset adapter's edge availability assumption.

Command used:

```powershell
.venv\Scripts\python.exe -m ml.models.train_gcn --data data/processed/elliptic-v1 --output artifacts/elliptic-gcn-run-1 --seed 17 --epochs 40 --hidden 32
```

The run wrote weights and per-test predictions under the Git-ignored `artifacts/elliptic-gcn-run-1/`. It trained from 16,855 labels available by step 20, with 1,234 released validation rows and 16,670 labeled test rows (1,083 positive). Test PR-AUC was 0.0986, ROC-AUC 0.6953, F2 0.3521, and false-positive rate 0.4038 at the validation-selected threshold. These are single-seed initial results, not a completed study. The three-step label delay is simulated, feature availability provenance is uncertain, and no confidence intervals or repeated seeds were run. GAT/GraphSAGE comparisons, calibration analysis, graph-size profiling, and production serving remain open. This model is not exposed by the UI or API.

The trainable GCN tests cover temporal snapshot exclusion and deterministic training/serialization on a small synthetic fixture. They do not establish scientific validity of the Elliptic result.
