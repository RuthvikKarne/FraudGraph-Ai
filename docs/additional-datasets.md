# Additional dataset candidates

The proposal lists Elliptic as the primary transaction graph and IEEE-CIS, DGraph-Fin and PaySim as optional sources. Only Elliptic and the small generated fixture are currently supported by runnable data preparation. No additional dataset was downloaded or accepted under its terms in this turn.

| Dataset | Fit for this project | Access and terms gate |
|---|---|---|
| [DGraph-Fin](https://dgraph.xinye.com/dataset) | Best next graph comparison candidate: a large temporal user-contact graph for fraud detection. Its node/edge semantics differ from transaction flow, and its size needs memory and sampling review. | Official site provides download information. Review the dataset's current registration and license terms before acquisition; no license conclusion is recorded here. |
| [IEEE-CIS Fraud Detection](https://www.kaggle.com/c/ieee-fraud-detection) | Useful tabular card-not-present comparison, but it does not provide a transaction-flow graph by itself. Do not fabricate graph edges from shared anonymized fields. | Kaggle competition rules restrict data use to non-commercial purposes and require suitable protections against access/redistribution. Read and accept current rules through the account before downloading. |
| [PaySim](https://www.kaggle.com/datasets/ealaxi/paysim1) | Synthetic mobile-money transactions useful for software demonstrations and simulated temporal graph construction, not real-world validation. | Confirm the current Kaggle dataset license and terms before download. No files or adapter are present. |

## Recommended sequence

1. Add DGraph-Fin only after its terms are reviewed and a machine-memory plan is approved. Preserve its user-contact edge semantics and original class definitions.
2. Add IEEE-CIS as a separate temporal tabular benchmark. Define a causal split and keep it separate from graph-model comparisons unless a defensible relationship source is available.
3. Add PaySim as an explicitly synthetic pipeline fixture after reviewing its terms; never combine its results with real benchmark claims.

Store manually obtained files under dataset-specific folders in ignored `data/raw/`. Each adapter must validate schema, identifiers, time ordering, label availability, and license provenance before preprocessing. Raw data and data-derived weights remain local until redistribution rights are confirmed. Do not upload restricted files here or commit them.
