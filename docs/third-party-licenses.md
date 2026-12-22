# Third-party license review

Project distribution status: **no license selected**. This document reviews upstream references/dependencies only and does not grant a license to FraudGraph AI project files. Obtain a rights-holder decision before choosing and adding a root `LICENSE` file.

No third-party runtime code or external skill is installed or copied by this phase. Repository links, commit metadata and original review notes are recorded in [skills-registry.md](skills-registry.md) and [reference-audit.json](reference-audit.json).

This is an initial compatibility screening, not legal clearance. API SPDX detection is evidence, not a substitute for reading the exact file license. MIT/BSD/Apache-classified candidates can be considered for permissive distribution subject to their notices and terms; transitive packages, datasets, documentation, assets and hosted services require separate review. Project license remains undecided, so final distribution compatibility is not yet asserted.

| Classification | Handling before adoption |
| --- | --- |
| MIT / BSD-3-Clause | Read pinned license, retain copyright and license notices; check included assets and dependency licenses |
| Apache-2.0 | Preserve license/NOTICE where present, document modifications and review applicable terms |
| NOASSERTION / missing / per-file | Block copying/installing until exact applicable terms are identified; linking/reference-only use for now |
| System Design Primer | README explicitly states CC BY 4.0 although API reports NOASSERTION; do not treat documentation license as software MIT |
| External skills | Review each SKILL.md and its scripts/assets; repository-wide detection may miss mixed licenses |
| Neo4j ecosystem | Python client, GraphRAG library, database edition and plugins have separate licensing scopes |
| Datasets | Elliptic/IEEE-CIS/PaySim access and redistribution checked individually in Phase 2; public availability is not unrestricted permission |

Before release, generate dependency/license inventory from resolved locks, include required notices and confirm project license with the owner. No training data has been downloaded. No third-party README text is redistributed in the audit.
