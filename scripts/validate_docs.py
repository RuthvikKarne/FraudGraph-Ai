"""Offline checks for planning documentation presence, links and audit integrity."""
import ast
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ['AGENTS.md', 'README.md', 'PROJECT_STATUS.md', 'TASKS.md', 'DECISIONS.md', 'TEST_REPORT.md',
            'docs/PRD.md', 'docs/requirements.md', 'docs/research-specification.md',
            'docs/literature-matrix.md', 'docs/engineering-standards.md', 'docs/skills-registry.md',
            'docs/third-party-licenses.md', 'docs/roadmap.md', 'docs/dependency-compatibility.md',
            'docs/environment.md', 'docs/architecture/proposal.md',
            'docs/architecture/decisions/0001-phase-zero-foundation.md']
REQUIRED += ['docs/architecture/' + name + '.md' for name in
             ['README', 'system-design', 'data-model', 'graph-schema', 'workflows',
              'api-contracts', 'threat-model', 'recovery', 'capacity']]

def main():
    errors = []
    for name in REQUIRED:
        path = ROOT / name
        if not path.exists() or not path.read_text(encoding='utf-8').strip():
            errors.append(f'Missing/empty: {name}')
    documents = list(ROOT.glob('*.md')) + list((ROOT / 'docs').rglob('*.md'))
    links = 0
    for path in documents:
        text = path.read_text(encoding='utf-8-sig')
        if len(re.findall(r'^```', text, re.M)) % 2:
            errors.append(f'Unbalanced code fences: {path.name}')
        for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)', text):
            if '://' in target or target.startswith('#'):
                continue
            links += 1
            if not (path.parent / target.split('#')[0]).exists():
                errors.append(f'Broken local link: {path.name}: {target}')
    records = json.loads((ROOT / 'docs/reference-audit.json').read_text(encoding='utf-8'))
    if len(records) != 23 or len({r['repository'] for r in records}) != 23:
        errors.append('Reference inventory must contain 23 unique requested repositories')
    for item in records:
        if not re.fullmatch('[0-9a-f]{40}', item.get('commit', '')):
            errors.append(f'Missing exact commit: {item["repository"]}')
        if 'readme' in item:
            errors.append('Do not redistribute full upstream READMEs')
    for path in (ROOT / 'scripts').glob('*.py'):
        ast.parse(path.read_text(encoding='utf-8'), filename=str(path))
    for error in errors:
        print('FAIL:', error)
    print(f'{len(documents)} Markdown files; {links} local links; {len(records)} references; {len(errors)} errors')
    return bool(errors)

if __name__ == '__main__':
    raise SystemExit(main())
