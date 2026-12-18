"""Standard-library, CPU-only dataset preparation. Labels never enter features."""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
from statistics import median

def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def split(step: int) -> str:
    if not 1 <= step <= 49:
        raise ValueError('step must be between 1 and 49')
    return 'train' if step <= 29 else 'validation' if step <= 34 else 'test'

def synthetic() -> tuple[list[dict], list[tuple[str, str]]]:
    rows = []
    for step in range(1, 50):
        for offset in range(10):
            n = (step - 1) * 10 + offset
            rows.append({'id': f'synthetic:tx:{n:04}', 'step': step, 'observed_step': step,
                         'label_available_step': step + 3, 'label': None if n % 7 == 0 else int(n % 23 == 0),
                         'features': [float((n * 17) % 997), float(offset), float(step % 7)],
                         'sender': f'synthetic:account:{n % 31}',
                         'receiver': f'synthetic:account:{(n + 11) % 31}'})
    # Synthetic transaction flow edges; account fields remain separate identities.
    edges = [(rows[i - 1]['id'], rows[i]['id']) for i in range(1, len(rows))]
    return rows, edges

def elliptic(folder: Path) -> tuple[list[dict], list[tuple[str, str]]]:
    labels = {}
    with (folder / 'elliptic_txs_classes.csv').open(newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ['txId', 'class']:
            raise ValueError('Invalid class header')
        for row in reader:
            if row['txId'] in labels or row['class'] not in {'1', '2', 'unknown'}:
                raise ValueError('Duplicate ID or invalid label')
            labels[row['txId']] = {'1': 1, '2': 0, 'unknown': None}[row['class']]
    rows = []
    seen = set()
    with (folder / 'elliptic_txs_features.csv').open(newline='', encoding='utf-8-sig') as f:
        for raw in csv.reader(f):
            if len(raw) != 167:
                raise ValueError('Expected ID, step, 93 local and 72 aggregate features')
            identity = raw[0]
            if identity in seen or identity not in labels:
                raise ValueError('Duplicate feature ID or missing class record')
            seen.add(identity)
            step = int(raw[1])
            split(step)
            values = [None if x.strip() == '' else float(x) for x in raw[2:]]
            if any(x is not None and not math.isfinite(x) for x in values):
                raise ValueError('Non-finite numeric feature')
            rows.append({'id': 'elliptic:tx:' + identity, 'step': step, 'observed_step': step,
                         'label_available_step': step + 3, 'label': labels[identity],
                         'features': values[:93]})  # Exclude neighbor aggregates by policy.
    if seen != set(labels):
        raise ValueError('Class and feature ID sets differ')
    edges = []
    with (folder / 'elliptic_txs_edgelist.csv').open(newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ['txId1', 'txId2']:
            raise ValueError('Invalid edge header')
        for row in reader:
            edges.append(('elliptic:tx:' + row['txId1'], 'elliptic:tx:' + row['txId2']))
    return rows, edges

def validate(rows: list[dict], edges: list[tuple[str, str]]) -> None:
    if not rows:
        raise ValueError('Empty dataset')
    ids = {r['id'] for r in rows}
    width = len(rows[0]['features'])
    if len(ids) != len(rows) or not width:
        raise ValueError('Duplicate IDs or empty features')
    for row in rows:
        split(row['step'])
        if row['label'] not in (None, 0, 1) or row['observed_step'] < row['step'] or row['label_available_step'] < row['step']:
            raise ValueError('Invalid label or temporal availability')
        if len(row['features']) != width or any(x is not None and not math.isfinite(x) for x in row['features']):
            raise ValueError('Invalid feature vector')
    if len(edges) != len(set(edges)):
        raise ValueError('Duplicate edges')
    if any(a not in ids or b not in ids for a, b in edges):
        raise ValueError('Dangling edge')

def observable(rows: list[dict], edges: list[tuple[str, str]], cutoff: int) -> tuple[list[dict], list[tuple[str, str]]]:
    visible = [dict(r, label=r['label'] if r['label_available_step'] <= cutoff else None)
               for r in rows if max(r['step'], r['observed_step']) <= cutoff]
    ids = {r['id'] for r in visible}
    return visible, [(a, b) for a, b in edges if a in ids and b in ids]

def fit(rows: list[dict]) -> list[dict]:
    train = [r for r in rows if split(r['step']) == 'train']
    if not train:
        raise ValueError('No training rows')
    result = []
    for j in range(len(train[0]['features'])):
        known = [r['features'][j] for r in train if r['features'][j] is not None]
        if not known:
            raise ValueError('All-missing training feature; explicit feature removal required')
        center = median(known)
        values = [center if r['features'][j] is None else r['features'][j] for r in train]
        mean = sum(values) / len(values)
        scale = math.sqrt(sum((x - mean) ** 2 for x in values) / len(values)) or 1.0
        result.append({'median': center, 'mean': mean, 'scale': scale})
    return result

def prepare(rows: list[dict], edges: list[tuple[str, str]], output: Path, kind: str, sources: dict) -> dict:
    validate(rows, edges)
    rows = sorted(rows, key=lambda r: (r['step'], r['id']))
    transform = fit(rows)
    if output.exists() and any(output.iterdir()):
        raise ValueError('Output must be new or empty; preserve immutable versions')
    output.mkdir(parents=True, exist_ok=True)
    def write(name: str, value: object) -> None:
        (output / name).write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    stats = {}
    for name in ('train', 'validation', 'test'):
        selected = [r for r in rows if split(r['step']) == name]
        stats[name] = {'rows': len(selected), 'illicit': sum(r['label'] == 1 for r in selected),
                       'licit': sum(r['label'] == 0 for r in selected), 'unknown': sum(r['label'] is None for r in selected),
                       'missing_values': sum(x is None for r in selected for x in r['features'])}
        data = []
        for r in selected:
            scaled = [(t['median'] if x is None else x) - t['mean'] for x, t in zip(r['features'], transform)]
            data.append(dict(r, features=[x / t['scale'] for x, t in zip(scaled, transform)]))
        write(name + '.json', data)
    write('edges.json', sorted(edges))
    write('transform.json', transform)
    manifest = {'schema_version': 1, 'kind': kind, 'synthetic': kind == 'synthetic', 'sources': sources,
                'split_steps': {'train': [1, 29], 'validation': [30, 34], 'test': [35, 49]},
                'label_delay_steps': 3, 'delay_is_simulated': True, 'statistics': stats,
                'feature_width': len(transform), 'edge_count': len(edges),
                'files': {p.name: digest(p) for p in sorted(output.iterdir()) if p.is_file()}}
    write('manifest.json', manifest)
    return manifest

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kind', choices=['synthetic', 'elliptic'], required=True)
    parser.add_argument('--input', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.kind == 'elliptic':
        if not args.input:
            parser.error('--input is required for Elliptic')
        rows, edges = elliptic(args.input)
        sources = {p.name: digest(p) for p in sorted(args.input.glob('elliptic_txs_*.csv'))}
    else:
        rows, edges = synthetic()
        sources = {'generator_sha256': digest(Path(__file__))}
    result = prepare(rows, edges, args.output, args.kind, sources)
    print(json.dumps(result['statistics'], indent=2))

if __name__ == '__main__':
    main()
