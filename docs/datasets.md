# Phase 2 dataset engineering

Implemented with Python 3.11 standard library; no new runtime dependencies. Run from repository root:

```powershell
python -m ml.datasets.pipeline --kind synthetic --output data/processed/demo-run-1
python -m unittest discover -s tests -v
```

Output must be new or empty. Each run writes train/validation/test JSON, edges, fitted transform and manifest containing source/output SHA-256 hashes and measured class/missing-value statistics. Compare manifests and file hashes to detect changes; these hashes identify downloaded bytes but are not publisher authenticity attestations.

## Synthetic data card

The committed `data/synthetic/v1` contains 490 deterministic transactions across 49 steps, 489 synthetic flow edges and separate synthetic sender/receiver account identifiers. This is invented demonstration data, not real financial activity or benchmark evidence. Labels follow a simple modular rule, include unknowns and become available after three simulated steps. Features are artificial numeric patterns, not bank measurements. No external dataset was copied. It is suitable for pipeline/availability tests only; its small positive counts and artificial correlations make it unsuitable for accuracy or generalization claims.

Split: steps 1–29 train (290 rows), 30–34 validation (50), 35–49 test (150). Actual class counts are in manifest.json. Synthetic transaction-flow edges do not assert account ownership or real payment provenance. Account IDs are distinct from transaction IDs.

## Elliptic data card and acquisition

Primary source: [Elliptic dataset release](https://medium.com/elliptic/the-elliptic-data-set-opening-up-machine-learning-on-the-blockchain-e0a343d99a14), [Kaggle distribution](https://www.kaggle.com/datasets/ellipticco/elliptic-data-set). The release describes transaction-node classification with licit, illicit and unknown labels and 49 time steps. Nodes must not be relabeled as bank accounts.

Download from the publisher's Kaggle page using your own account after reviewing the current dataset terms. Extract these files into ignored `data/raw/elliptic/`: elliptic_txs_features.csv, elliptic_txs_classes.csv, elliptic_txs_edgelist.csv. Do not commit source files, credentials or processed Elliptic derivatives. Record the license text/version and access date locally before use. Current redistribution permission has not been verified; conflicting third-party license descriptions are not authoritative. No automatic download or acceptance of terms occurs here.

```powershell
python -m ml.datasets.pipeline --kind elliptic --input data/raw/elliptic --output data/processed/elliptic-v1
```

Adapter expects headerless feature rows of 167 columns (ID, step, 93 local values, 72 neighbor aggregates); class headers txId,class; edge headers txId1,txId2. Classes 1/2/unknown map to 1/0/null. Unknown is never a negative. It rejects duplicate IDs/edges, mismatched label ID sets, dangling edges, nonfinite numbers and invalid steps. Blank numeric fields are missing; malformed numbers fail.

Only the 93 local numeric features enter preprocessing. Neighbor aggregates are excluded because their availability may include future neighbors. Local features are still anonymized: this exclusion alone does not prove their real-time availability. Full feature provenance remains a research limitation. No real-file statistics or performance claims are made; the adapter has only been tested against an artificial schema fixture so far.

## Temporal and preprocessing contract

Feature-wise median imputation, mean and population standard deviation are fitted using steps 1–29 only, including unlabeled training observations. Constant features use scale 1; all-missing training columns fail explicitly. Label and step are excluded from model feature vectors. Stored output retains eventual labels for evaluation; consumers MUST use observable() or equivalent release masking before sequential learning. Do not train directly on unreleased labels in exported files.

observable(rows, edges, cutoff) filters future/late-observed nodes, masks unreleased labels and excludes edges whose endpoints are unavailable. Since original edge observation times are not supplied, the assumption is availability at the later endpoint observation step; within-step order is unknown. All label delays are simulated, not measured investigator delays. Preprocessing is for post-training evaluation starting after step 29, not online claims within the training prefix.

IEEE-CIS and PaySim remain optional and unimported. Their terms and adapters require separate review. Full Elliptic integrity, memory/runtime profiling and data-card statistics remain blocked until authorized source files are available.
