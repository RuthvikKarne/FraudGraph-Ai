# Dynamic graph demo and research proposal mapping

The attached proposal is a research plan, not a data source or evidence that any model has trained. It calls for a chronological transaction graph, past-only visibility, delayed labels, model risk estimates, graph explanations, and separately evaluated GraphRAG. The current feature implements only the interactive temporal graph view over the committed synthetic fixture.

## What is implemented

- `GET /api/v1/graphs?cutoff=1..49` returns transactions visible by the selected simulated observation step and edges whose endpoints are visible.
- Labels are returned only when the fixture's simulated `label_available_step` is no later than the cutoff. Unknown labels remain null.
- Optional `center` and bounded `hops` return a local neighborhood. The API caps the response and marks truncation.
- `apps/web/graphs.html` draws the API response as an interactive, time-positioned SVG network. The page no longer charts train/validation/test composition.
- API and UI tests cover time cutoffs, delayed labels, neighborhood queries, bounds, and visible synthetic-data disclosure.

## Limits and next research gates

All graph records and links are generated demonstration data. The graph does not contain real transactions, GNN predictions, learned risk scores, or evidence for a fraud claim. The API currently loads the small committed fixture into memory for each request; it is not a streaming ingestion service or persistent graph store.

The proposal's full predictive experiments require temporal GNN implementations, causal feature provenance, and preregistered evaluation. The user supplied the three Elliptic CSVs; they are now stored under Git-ignored `data/raw/elliptic/`. The adapter validated and prepared them into ignored `data/processed/elliptic-v1/`. Pinned logistic regression, random forest and XGBoost baselines were trained with the chronological protocol; local run reports and model files are in ignored `artifacts/elliptic-baseline-run-1/`. This is baseline training on Elliptic, not a temporal GNN or the proposal's complete experiment. The uploaded data's current terms and derivative/redistribution rights still need owner review before sharing data-derived artifacts. PyTorch/PyG remain unavailable. The interactive API graph still uses the synthetic fixture; it does not display Elliptic records or baseline predictions. The locally smoke-tested service is not a production deployment.

Next gates: obtain dataset access under its terms; validate files and event/observation/label availability; restore dependency access and train/validate/test the pinned baseline; implement and train temporal GNN variants; evaluate calibration, PR-AUC, false positives, compute and explanations; then add model-backed graph annotations only from versioned artifacts and maintain human review. Production deployment also requires authentication, persistent storage, monitoring, and security review.
