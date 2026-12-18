# Financial graph and evidence schema

Dataset version is a mandatory graph namespace. Graphs are projections, never independent ground truth. Every entity/edge has an immutable source reference, source version, event step/time and observed_at. User access is enforced before traversal and again before evidence is returned.

```mermaid
flowchart LR
    subgraph Elliptic
        T1[Transaction node] -->|FLOWS_TO| T2[Transaction node]
    end
    subgraph Synthetic_account_demo
        A[Account] -->|SENDS| T[Transaction]
        T -->|RECEIVED_BY| B[Account]
        T -->|AT_MERCHANT| M[Merchant]
        A -->|USES_DEVICE| D[Device]
    end
    subgraph Investigation_projection
        C[Case] -->|REVIEWS| P[Prediction]
        P -->|SCORES| X[Dataset-qualified transaction]
        R[Report claim] -->|CITES| E[Evidence version]
        E -->|RESOLVES_TO| S[Source version and locator]
    end
```

No account/device/merchant nodes are inferred from Elliptic transaction IDs. Separate adapters validate allowed node and edge types; a mixed graph request is rejected. Direction of Elliptic edges is preserved. Duplicate source edges deduplicate using stable dataset edge keys. Self-loops used internally by a GNN are transformations, not displayed financial relationships.

For cutoff step k, include observed transaction nodes at or before k and edges whose endpoints and relation are observable by k. Source files without independent edge observation times need an explicit benchmark availability assumption: edge becomes known no earlier than the maximum endpoint step. Document this assumption; it does not establish real-time causal availability. For strict previous-snapshot features use <k instead of <=k. Unknown labels remain excluded from supervised losses and are never displayed as legitimate.

API graph expansion defaults: depth 1, maximum depth 2, 200 nodes and 500 edges per response. Stable cursor binds dataset, cutoff, filters, scope and projection version. Return truncated=true and continuation cursor when limits are hit; never imply complete network coverage. Queries time out at 2 seconds initially. These are proposed limits to benchmark.

Evidence identity: evidence_id + source_version + locator + content_sha256. Locator is a source row ID, graph path edge IDs, document chunk/page or explanation feature index. Verifier checks access, version/hash, availability cutoff and whether content supports the claim. Citation existence alone is insufficient. Deleted/expired evidence yields unresolved status and invalidates report verification until re-reviewed.

Projection rebuild: select source manifest -> build isolated projection generation -> verify counts/types/source links and cutoffs -> publish generation pointer atomically. Retain previous generation for rollback within retention policy. Projection watermark and source manifest hash are returned with every graph response.
