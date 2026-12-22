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

Phase 11: `python -m unittest tests.test_evidence -v` passed 3 tests for immutable versions, workspace/case scoping, graph traversal, relation allowlist and bounds. No Neo4j or persistent database was used.

Phase 12: `python -m unittest tests.test_retrieval -v` passed 3 tests for ranking metrics, deterministic retrieval modes and invalid inputs. No semantic embeddings, human-judged corpus or retrieval-quality experiment was run.

Phase 13: `python -m unittest tests.test_report_draft -v` passed 3 tests for provider unavailable behavior, access/cutoff citation filtering and unsupported-ID flags. Fake provider only; no paid or local LLM was invoked.

Phase 14: `python -m unittest tests.test_workflow -v` passed 3 tests for success, denial, abstention, step budget and deadline. One initial fake-clock fixture had too few ticks to trigger the intended deadline; corrected fixture, no workflow code change. No LLM or persistent agent runtime executed.

Phase 15: `python -m unittest tests.test_api -v` passed 3 FastAPI TestClient tests covering health/request ID, explicit unavailable/empty states, input validation and normalized HTTP errors. `python -m unittest discover -s tests -q` ran 55 tests: 52 passed, 3 skipped because baseline ML dependencies are unavailable. A local Markdown link scan found 43 Markdown files and zero broken local links. API limitations: no auth/authz, durable jobs, database, populated records, clean-environment dependency install or deployment smoke test. Phase 15 acceptance is incomplete. No performance or security claim is made.

Phase 16: added a static responsive workspace shell linked to status/model/alert API endpoints with explicit no-data/offline states. `tests/test_web_ui.py` contains local structural checks for language/landmarks/skip link, responsive/reduced-motion/focus CSS, demo disclosure and API state handling. Browser automation, screenshot review, keyboard end-to-end, and screen-reader checks were not run. No real investigations or prediction APIs exist; Phase 16 acceptance remains incomplete.

Phase 17: focused command `python -m unittest tests.test_api tests.test_report_draft tests.test_retention -v` passed 11 tests. Full `python -m unittest discover -s tests -q` ran 62 tests: 59 passed and 3 baseline ML tests skipped. Tests check API security headers, redacted validation error shape, declared oversized body response, report prompt delimiters, malformed provider output abstention, and retention UTC boundaries/input validation. Retention is calculation only, not persisted deletion. No authentication, database deletion/audit, real provider capture or browser security evaluation ran. The `Content-Length` guard is not streaming request enforcement. No security certification claim is made.

Phase 18: `python scripts/experiment_readiness.py` wrote `docs/experiment-readiness.md` and `.json`; all nine registered experiments A–I are marked blocked based on current inputs. `python -m unittest tests.test_experiment_readiness -v` passed 2 tests for complete experiment coverage and honest no-results reporting. No experiment or benchmark ran. Missing prerequisites are listed per experiment. This readiness check does not validate results or estimate uncertainty.

Phase 19: `python -m unittest tests.test_integration_release -v` passed 3 cross-module tests: temporal prediction and delayed-label release, scoped evidence retrieval through report/workflow, and denied access before report generation. Initial temporal fixture assigned an availability time before observation; the state machine correctly withheld it. Fixture corrected to a causally valid sequence, then all three tests passed. Full regression result is recorded below. Phase 19 remains partial/blocked as detailed in `docs/phase19-release-gates.md`.

Phase 20: edited CI to install `requirements-ci.txt`, run `pip check`, documentation validation and full unittest suite; added Dockerfile/.dockerignore and runtime status document. `docker info` reports missing Docker Desktop Linux engine pipe. No image was built, no clean dependency install was attempted successfully, and CI has not run remotely. Migration/restore/monitoring behavior has no executable implementation. Configuration/static checks only; Phase 20 remains incomplete.

Phase 21: documentation-only deliverables include revised README commands/status, `CONTRIBUTING.md`, `SECURITY.md`, `docs/data-card.md`, and `docs/model-card.md`. No trained-model data or benchmark numbers were added. No screenshot was generated. No project license was selected or added; rights-holder decision is outstanding. Validation is the repository doc/link checker and full tests recorded below; this does not validate product operation or legal rights.

Phase 22: no manuscript or results were generated because no experiments have executed and verified literature review is incomplete. Added `docs/phase22-manuscript-readiness.md` with evidence prerequisites. This is a readiness assessment, not scientific research output.

Local UI follow-up: API port 8000 was occupied in the user's environment; API was started on 8001. Updated the UI to accept an `api` query parameter for this port selection. The standard-library full suite and docs checks were rerun after this change (see latest totals below). Browser verification remains blocked by local-service reachability in this tool environment.

Frontend page follow-up: added `apps/web/investigations.html`, `models.html`, and `research.html` with route-specific content and shared navigation; guarded shared JS updates for page-specific DOM. `python -m unittest tests.test_web_ui -v` passed 3 UI structure checks; full suite ran 69 tests, 66 passed and 3 ML tests skipped. `python scripts/validate_docs.py` found 51 Markdown files, 76 local links and zero errors. `node --check apps/web/app.js` passed. Live navigation and document-link behavior has not been confirmed after this change.

Feature follow-up: added `graphs.html` with accessible SVG bars whose label counts and split rows are checked against the committed synthetic manifest, sign-in/sign-up preview pages with disabled controls (no auth backend), `.env.example`, and `docs/configuration.md`. A test expectation initially used wording different from the template; corrected. Latest UI tests: 4 passed. Full suite: 70 tests, 67 passed and 3 ML skips. Docs: 52 Markdown files, 83 local links, 0 errors. JS syntax check passes. No live authentication or model metrics are implied.

Optional Gemini/Groq integration: `python -m unittest tests.test_llm_providers tests.test_api -v` passed 10 tests (adapter payloads/headers, response parsing, configuration, sanitized provider failures and API contracts). Full `python -m unittest discover -s tests -q` ran 74 tests: 71 passed, 3 optional ML dependency tests skipped. `python scripts/validate_docs.py` found 52 Markdown files, 84 local links, 23 references and 0 errors. `node --check apps/web/assistant.js` and `node --check apps/web/app.js` passed. `git diff --check` passed; Git printed line-ending normalization warnings on existing working files. Tests mock HTTP; no live Gemini/Groq request or clean dependency reinstall was performed. Provider credentials are absent and the provider is disabled by default.

Dynamic graph and synthetic baseline follow-up: `python -m unittest tests.test_api tests.test_web_ui -v` covered temporal graph cutoff, delayed-label, neighborhood, invalid-bound cases and the dynamic UI. After installing pinned requirements into `.venv`, `.venv\\Scripts\\python.exe -m ml.baselines.train --data data/synthetic/v1 --output artifacts/synthetic-baseline-run-1` successfully trained logistic regression, random forest and XGBoost; artifacts are ignored and local. The fixture's test split has 129 labeled rows but only six positives; generated-data results are pipeline smoke evidence only, not benchmark performance. `.venv\\Scripts\\python.exe -m unittest discover -s tests -q` ran 77 tests and passed all 77. `.venv\\Scripts\\python.exe -m pip check` reported no broken requirements. `python scripts/validate_docs.py` found 53 Markdown files, 86 local links, 23 references and 0 errors. `node --check apps/web/graph.js`, `app.js`, and `assistant.js` passed. `git diff --check` passed with line-ending warnings. Local API/UI smoke check: `/health` returned `ok`, cutoff 5 returned 50 nodes and 49 edges, page returned HTTP 200. Temporary services were stopped after smoke validation. No Elliptic benchmark or GNN training was run: raw data and PyTorch/PyG are absent.

Elliptic follow-up: the user-uploaded CSVs were verified by the existing adapter and stored under ignored `data/raw/elliptic/`; prepared output is ignored at `data/processed/elliptic-v1/`. `.venv\\Scripts\\python.exe -m ml.baselines.train --data data/processed/elliptic-v1 --output artifacts/elliptic-baseline-run-1` completed for logistic regression, random forest and XGBoost. Dataset counts: train 120,804; validation 15,461; test 67,504. Test metrics exclude unknown labels (support 16,670; positives 1,083). Outputs remain local under ignored artifacts. This is a single tabular baseline run; no temporal GNN, multi-seed uncertainty, or complete proposal experiment was run. Data and derived artifacts were not staged.

Phase 5 GCN follow-up: installed PyTorch `2.7.0+cpu` via the official CPU wheel index and trained `ml.models.train_gcn` on the prepared Elliptic data (seed 17, 40 epochs, hidden width 32). Run output: `artifacts/elliptic-gcn-run-1/`; training support 16,855, validation support 1,234, test support 16,670 (1,083 positive). Test PR-AUC 0.098601, ROC-AUC 0.695340, F2 0.352113, false-positive rate 0.403798. This is one run; no repeated seeds/intervals, GAT/GraphSAGE comparison, or calibration study. Added API metadata and prediction routes that omit labels, plus a model registry score table. Dataset candidate terms are recorded in `docs/additional-datasets.md`; none were downloaded. Final full test/docs/runtime checks are recorded after this entry.

Website model exposure: API returns one local research model and 50 predictions for step 35; prediction responses omit true labels. The model page returned HTTP 200 and includes `models.js`. API health returned `ok`. Full `.venv\\Scripts\\python.exe -m unittest discover -s tests -q`: 81 tests passed, no skips. `.venv\\Scripts\\python.exe -m pip check`: no broken requirements. `python scripts/validate_docs.py`: 54 Markdown files, 85 local links, zero errors. `node --check apps/web/models.js` and `git diff --check` passed (Git printed only LF/CRLF normalization warnings). Local servers were stopped after smoke validation; README contains launch commands. Candidate dataset notes were added, but no additional datasets were downloaded or added to training.
