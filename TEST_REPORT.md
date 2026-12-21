# Phase 0 validation report

Scope: documentation and environment inspection only. No application, ML or frontend test suite exists yet; no model training or benchmark execution occurred.

Environment commands executed: git status / file inventory; Python, Node, npm and Docker versions; nvidia-smi; docker info; PowerShell CIM hardware queries. Versions/GPU returned successfully. Docker engine check failed (missing named pipe); CIM access denied. These are recorded environment limitations, not passing runtime checks.

Reference collection: public GitHub API requests succeeded for initial records, then returned rate limits. Connected GitHub reads completed remaining commit metadata and README review. No upstream scripts executed. Full text literature review and component-level license/compatibility validation remain outstanding.

Offline validation commands and results are recorded after final document generation below. Checks cover required document presence, local Markdown links, code-fence balance, unique reference inventory, full commit hashes and Python script syntax. They do not validate external URL availability, Mermaid rendering, scientific correctness or runtime compatibility.

Executed results:

| Command | Actual outcome |
| --- | --- |
| `python scripts/finalize_reference_review.py` | 23 records rendered; all exact commit hashes present |
| `python scripts/validate_docs.py` | 18 Markdown files, 24 local links, 23 references, 0 errors |
| `git diff --check` | Exit 0; no whitespace errors in tracked diff (new files separately covered by documentation checks) |

An initial metadata inspection encountered Windows console Unicode encoding failure; rerunning with UTF-8 output succeeded. Initial sandbox public-network request failed DNS; approved network execution and connector fallback supplied the review data. These failures did not produce application test results.

# Phase 1 validation report

Scope: system design and generated contract consistency. No HTTP server, database, model or frontend exists yet. No runtime security or recovery test is claimed.

| Executed command | Actual outcome |
| --- | --- |
| `python scripts/build_contracts.py` | Generated OpenAPI JSON: 32 paths, 36 operations, 51 schemas |
| `python scripts/validate_docs.py` | 30 Markdown files, 44 local links, 23 references, 0 errors |
| `python -m unittest discover -s tests -v` | 7 tests passed |
| `git diff --check` | Exit 0, no whitespace errors in tracked changes |

Tests check generated-file drift, reference resolution, authentication/access annotations and required mutation headers, path parameter/operation ID consistency, temporal/money/feedback/promotion schema boundaries, bounded list/graph contracts and asynchronous jobs for slow operations. These checks do not implement business rules or exercise requests. Initial run passed; after fixing model artifact nullability, user version output and job metadata/Location headers, regeneration and all seven tests passed again.

Limitations: no full OpenAPI specification validator installed; Mermaid diagrams have not been rendered. CI workflow is written but not pushed/executed remotely. Recovery RPO/RTO, capacity and rate limits are design targets only. Runtime dependencies remain uninstalled. Phase 0 environment/research/license limitations still apply.

# Phase 2 executed validation

`python -m ml.datasets.pipeline --kind synthetic --output data/synthetic/v1` succeeded: 290 training, 50 validation, 150 test rows. Illicit/licit/unknown counts respectively: 11/237/42, 1/42/7, 6/123/21. These are synthetic fixture counts, not benchmark metrics.

`python -m unittest discover -s tests -v`: 13 tests passed (7 contract, 6 dataset). Covered deterministic bytes, immutable output directory, future node/edge/label masking, train-only transform isolation, missing-value handling, unknown labels, invalid/duplicate/dangling data and Elliptic schema/aggregate exclusion on an artificial fixture. No full Elliptic import or model training executed.

# Phase 3/4 follow-up

Phase 3 dependency retry: `.venv\Scripts\python -m pip install -r requirements-baselines.txt` failed again with DNS resolution errors against `/simple/numpy/`. No baseline model ran. `python -m unittest discover -s tests -v` ran 20 tests: 17 passed and 3 baseline tests skipped because scikit-learn/XGBoost/joblib are unavailable.

Phase 4: `python -m ml.graphs.build --data data/synthetic/v1 --cutoff 49 --output data/processed/synthetic-graph-v1.json` succeeded with 490 nodes, 489 directed edges, 49 steps and 96 masked/unknown labels. Graph tests cover cutoff visibility, delayed labels, direction, edge availability, namespace, duplicate/self/dangling data and graph-grounded statistics. An initial test assertion incorrectly inspected source labels instead of constructed graph labels; corrected to inspect the produced graph, then all available tests passed. `python scripts/validate_docs.py`: 32 Markdown files, 45 local links, 23 references, 0 errors. `git diff --check` passed before the final docs update; run once more before publishing.

Phase 5: PyTorch and PyG availability check returned false for both. Added NumPy reference forward operators; `python -m unittest tests.test_gnn_reference -v` passed 3 tests after correcting GraphSAGE output shape. One initial test exposed that GraphSAGE returned hidden embeddings rather than one logit; added a deterministic output layer. Full suite result is pending final run. These tests validate operator shapes and inputs only, not trainable GNN acceptance.

Phase 6: `python -m unittest tests.test_temporal -v` passed 3 tests: future graph exclusion and predict-before-release, step/version rejection, and checkpoint round-trip/tamper rejection. These test state-machine contracts only; no temporal GNN training or metrics were produced.

Phase 7: `python -m unittest tests.test_drift -v` passed 4 tests, covering PSI, unlabeled-shift classification, verified-label degradation, controlled ADWIN-style and Page-Hinkley changes, and invalid inputs. Controlled tests are unit checks, not detector quality evaluation. No model predictions, Elliptic stream or false-alarm experiment was available.

Phase 8: `python -m unittest tests.test_replay -v` passed 4 tests for release-time gating, duplicate/unknown rejection, bounded replay/checkpoint integrity and forgetting calculation. An initial test found already learned examples were reconsidered at later steps; `receive` now filters `seen`. No model experiment ran.

Phase 9: `python -m unittest tests.test_adaptation -v` passed 3 tests for all actions, evidence gating, budget reservations and duplicate/invalid operations. Initial test prompted an explicit invariant that verified error requires released labels; added and retested. No model training or cost experiment executed.

Phase 10: `python -m unittest tests.test_explainability -v` passed 3 tests for additive logit contributions, baseline dependence, perturbation change and invalid inputs. No trained model explanation or empirical fidelity/stability result was generated. Initial test had a malformed function call and was corrected; production function unchanged.
