"""Render Phase 0 review metadata without redistributing upstream READMEs."""
import hashlib
import json
from pathlib import Path

NOTES = [
    'Architecture tradeoffs; reference only; README states CC BY 4.0; no runtime dependency.',
    'Scaling case studies; reference only; linked articles retain separate rights.',
    'ADR context/decision/consequences pattern; reference only; resolve license before template reuse.',
    'API/auth/deployment patterns; React/Vite and SQLModel differ from requested Next.js/SQLAlchemy.',
    'Experiment provenance and ML lifecycle; tutorial recommends Python 3.10; do not copy environment.',
    'Frontend-design candidate for Phase 16; per-skill license and scripts require review; not installed.',
    'Design/accessibility guidance for Phase 16; Python search tooling; review installer and skill before adoption.',
    'React performance and composition candidate; inspect per-skill license/instructions; not installed.',
    'Component source candidate; verify React/Tailwind peer versions and copied-file notices.',
    'Analytics reference; defer adoption to avoid duplicating Recharts/shadcn components.',
    'Interactive graph candidate; browser/client boundary and bounded graph size require testing.',
    'Charts candidate; React peer and accessibility checks required.',
    'Headless table candidate; test server pagination and React adapter compatibility.',
    'GNN implementation candidate; README Python 3.10–3.14; pair exact CPU torch/PyG wheels.',
    'Temporal memory reference; old research dependencies and event-time assumptions need port review.',
    'Camouflage/neighbor sampling reference; README inspected via web; old implementation with correction notes.',
    'Drift detector candidate; README Python >=3.11; verify delayed-label semantics.',
    'Replay/evaluation reference; defer full framework; check torch compatibility before adoption.',
    'Graph retrieval reference; README declares maintenance mode; avoid mandatory costly community indexing.',
    'Graph retriever candidate; README Python 3.10–3.14; experimental APIs excluded initially; license unresolved.',
    'Bounded stateful workflow candidate; independent of LangChain; review checkpoints and version constraints.',
    'Optional evaluation candidate; repository moved to vibrantlabsai/ragas; human adjudication still required.',
    'Tracking/registry candidate; review model loading security and dependencies; do not run README shell wizard.',
]

if __name__ == '__main__':
    path = Path('docs/reference-audit.json')
    records = json.loads(path.read_text(encoding='utf-8'))
    supplements = {r['repository']: r for r in json.loads(Path('docs/reference-supplement.json').read_text())}
    rows = []
    for record, note in zip(records, NOTES, strict=True):
        if record['repository'] in supplements:
            record.update(supplements[record['repository']])
            record.pop('error', None)
        content = record.pop('readme', None)
        if content:
            record['readme_sha256'] = hashlib.sha256(content.encode()).hexdigest()
        record['review_note'] = note
        repo = record.get('canonical_repository', record['repository'])
        sha = record.get('commit', 'unresolved')
        license_id = (record.get('license') or {}).get('spdx_id', 'unresolved/per-file')
        rows.append(f"| [{record['repository']}](https://github.com/{repo}/tree/{sha}) | `{sha}` | {license_id} | {record.get('pushed_at', 'unknown')}; archived={record.get('archived', 'unknown')} | {note} |")
    path.write_text(json.dumps(records, indent=2) + '\n', encoding='utf-8')
    intro = '''# Skills and engineering references

Reviewed 2026-12-18. Host supports SKILL.md-based skills. None of the external candidate skills were installed or executed; Phase 0 uses original project engineering guidance. Frontend skills are deferred to Phase 16, when their actual instructions, bundled scripts, license and installation mechanism must be reviewed. Other host document/browser/image skills are unnecessary for repository Markdown planning.

The table records all 23 explicitly requested repositories. Commits are exact review snapshots, not adopted dependency pins. README-level suitability and metadata were inspected; deep component documentation, per-file licenses and executable compatibility checks remain adoption gates. Last-push dates and archive flags are maintenance signals, not support guarantees. Microsoft GraphRAG explicitly reports maintenance mode; TGN/CARE-GNN/Avalanche have older activity.

The public API hit its rate limit; GitHub connector reads supplied remaining metadata/READMEs. CARE-GNN README was inspected through web search; its original API error is retained in the audit. Full README copies are excluded; hashes and source URLs preserve provenance.

| Repository / pinned source | Commit | API license classification | Last push / archive status | Intended use and compatibility decision |
| --- | --- | --- | --- | --- |
'''
    Path('docs/skills-registry.md').write_text(intro + '\n'.join(rows) + '\n', encoding='utf-8')
    license_doc = '''# Third-party license review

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
'''
    Path('docs/third-party-licenses.md').write_text(license_doc, encoding='utf-8')
    print(f'Rendered {len(records)} reference records; all commits present: {all(r.get("commit") for r in records)}')
