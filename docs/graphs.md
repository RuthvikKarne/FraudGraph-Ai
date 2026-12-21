# Phase 4 graph construction

The CPU graph builder uses only the Python standard library and consumes a hash-verified prepared dataset. Run:

```powershell
python -m ml.graphs.build --data data/synthetic/v1 --cutoff 20 --output data/processed/synthetic-graph-step20.json
```

Each output is immutable and contains dataset namespace, cutoff, ordered transaction nodes, directed FLOWS_TO edges, source features and label masked until release. Edges become observable at the later endpoint observation step because the dataset has no independent edge observation timestamp. Unknown labels remain null. Synthetic sender/receiver account identifiers stay in the dataset records; they are not falsely converted into transaction nodes in the Elliptic graph schema.

Validation rejects mixed dataset IDs, duplicate nodes/edges, self-relationships, dangling endpoints, invalid labels, non-finite features, count mismatches and future nodes/edges. Statistics are calculated from the graph object and include nodes per step and unknown-label count. Current builder materializes the complete graph in memory; pagination, neighbor sampling, graph storage and PyTorch Geometric adapters are not yet implemented. Do not use this serializer as a large-scale graph format or inference service.

Verification on the deterministic synthetic fixture at cutoff 49 produced 490 transaction nodes and 489 directed edges across 49 steps. This is synthetic pipeline output, not a real-world graph statistic. No PyG/GNN training or Elliptic data execution occurred.
