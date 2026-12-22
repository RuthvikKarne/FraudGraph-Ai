"""Train and evaluate a CPU GCN on causal Elliptic snapshots."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import random
import time
from pathlib import Path

import numpy as np
import torch
from torch import nn

from ml.baselines.train import metrics, threshold_for
from ml.baselines.train import load_data
from ml.datasets.pipeline import digest


class SnapshotGCN(nn.Module):
    def __init__(self, input_width: int, hidden_width: int = 32):
        super().__init__()
        self.first = nn.Linear(input_width, hidden_width)
        self.second = nn.Linear(hidden_width, 1)

    def forward(self, adjacency: torch.Tensor, features: torch.Tensor) -> torch.Tensor:
        hidden = torch.relu(torch.sparse.mm(adjacency, self.first(features)))
        return torch.sparse.mm(adjacency, self.second(hidden)).squeeze(1)


def _snapshot(rows: list[dict], edges: list[tuple[str, str]], cutoff: int):
    visible = [row for row in rows if row['step'] <= cutoff and row['observed_step'] <= cutoff]
    ids = {row['id']: index for index, row in enumerate(visible)}
    n = len(visible)
    if not n:
        raise ValueError('empty temporal snapshot')
    source, target = [], []
    for left, right in edges:
        if left in ids and right in ids:
            source.append(ids[left])
            target.append(ids[right])
    # Incoming directed messages plus self loops, matching the repository GCN reference.
    row_index = target + list(range(n))
    col_index = source + list(range(n))
    degree = np.bincount(np.asarray(row_index, dtype=np.int64), minlength=n).astype(np.float32)
    inv = np.power(np.maximum(degree, 1.0), -0.5)
    values = np.asarray([inv[r] * inv[c] for r, c in zip(row_index, col_index)], dtype=np.float32)
    indices = torch.tensor([row_index, col_index], dtype=torch.long)
    adjacency = torch.sparse_coo_tensor(indices, torch.from_numpy(values), (n, n)).coalesce()
    features = torch.tensor([row['features'] for row in visible], dtype=torch.float32)
    return visible, ids, adjacency, features


def _predict_by_event_step(model, rows, edges, selected, device):
    scores = {}
    for step in sorted({row['step'] for row in selected}):
        visible, local_ids, adjacency, features = _snapshot(rows, edges, step)
        targets = [row for row in selected if row['step'] == step]
        with torch.no_grad():
            probability = torch.sigmoid(model(adjacency.to(device), features.to(device))).cpu().numpy()
        for row in targets:
            scores[row['id']] = float(probability[local_ids[row['id']]])
    return scores


def train(data_dir: Path, output: Path, *, seed: int = 17, epochs: int = 40,
          hidden: int = 32, learning_rate: float = 0.01) -> dict:
    if output.exists():
        raise ValueError('Use a new run directory')
    if not 1 <= epochs <= 500 or not 1 <= hidden <= 256 or not 0 < learning_rate <= 1:
        raise ValueError('training parameters are outside supported bounds')
    manifest, splits = load_data(data_dir)
    rows = sorted([row for split in splits.values() for row in split], key=lambda row: (row['step'], row['id']))
    edges = [tuple(edge) for edge in json.loads((data_dir / 'edges.json').read_text(encoding='utf-8'))]
    cutoff = 20
    visible, local_ids, adjacency, features = _snapshot(rows, edges, cutoff)
    training = [row for row in visible if row['label'] is not None and row['label_available_step'] <= cutoff]
    if not training or len({row['label'] for row in training}) < 2:
        raise ValueError('step 20 snapshot needs both classes with released labels')
    y = torch.full((len(visible),), -1.0, dtype=torch.float32)
    for row in training:
        y[local_ids[row['id']]] = float(row['label'])
    train_index = torch.tensor([local_ids[row['id']] for row in training], dtype=torch.long)
    train_y = y[train_index]
    pos = float(train_y.sum())
    neg = float(len(train_y) - pos)
    if pos <= 0:
        raise ValueError('no positive labels are available by training cutoff')

    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.set_num_threads(1)
    device = torch.device('cpu')
    model = SnapshotGCN(features.shape[1], hidden).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate, weight_decay=1e-4)
    loss_fn = nn.BCEWithLogitsLoss(pos_weight=torch.tensor([neg / pos], dtype=torch.float32))
    started = time.perf_counter()
    for _ in range(epochs):
        model.train()
        optimizer.zero_grad(set_to_none=True)
        logits = model(adjacency, features)
        loss = loss_fn(logits[train_index], train_y)
        loss.backward()
        optimizer.step()
    training_seconds = time.perf_counter() - started
    model.eval()

    validation = [row for row in splits['validation'] if row['label'] is not None and row['label_available_step'] <= 34]
    test = [row for row in splits['test'] if row['label'] is not None and row['label_available_step'] <= 52]
    if not validation or not test:
        raise ValueError('validation and test must contain released labels')
    validation_scores = _predict_by_event_step(model, rows, edges, validation, device)
    test_scores = _predict_by_event_step(model, rows, edges, test, device)
    threshold, threshold_reason = threshold_for(
        [row['label'] for row in validation], [validation_scores[row['id']] for row in validation])

    output.mkdir(parents=True)
    weights_path = output / 'gcn.pt'
    torch.save({'state_dict': model.state_dict(), 'input_width': features.shape[1], 'hidden_width': hidden,
                'seed': seed, 'training_cutoff': cutoff}, weights_path)
    report = {
        'dataset_kind': manifest['kind'], 'synthetic': manifest['synthetic'], 'seed': seed,
        'dataset_manifest_sha256': digest(data_dir / 'manifest.json'),
        'training_data_cutoff': cutoff, 'training_label_availability_cutoff': cutoff,
        'training_support': len(training), 'training_positive_support': int(pos),
        'validation_support': len(validation), 'test_support': len(test),
        'temporal_protocol': 'Fit on snapshot <=20 using only labels available by20; score each validation/test row on its event-step snapshot; validation labels select threshold; test labels are read only after score generation.',
        'edge_policy': 'Directed source-to-target edges; messages aggregate incoming neighbors; edge is visible only when both endpoint observations are at or before cutoff.',
        'architecture': 'Two-layer sparse normalized GCN, 32 hidden units by default, ReLU, weighted BCE, Adam, CPU.',
        'epochs': epochs, 'hidden_width': hidden, 'learning_rate': learning_rate,
        'training_seconds': training_seconds, 'device': str(device), 'torch_version': torch.__version__,
        'python': platform.python_version(), 'weight_sha256': digest(weights_path),
        'threshold': threshold, 'threshold_reason': threshold_reason,
        'validation': metrics([row['label'] for row in validation],
                              [validation_scores[row['id']] for row in validation], threshold),
        'test': metrics([row['label'] for row in test],
                        [test_scores[row['id']] for row in test], threshold),
        'limitations': ['Single seed and run.', 'No GAT/GraphSAGE comparison.',
                        'Dataset node features have anonymized/uncertain real-time provenance.',
                        'Label delay of three steps is simulated by the preparation pipeline.']}
    (output / 'report.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    predictions = [{'id': row['id'], 'step': row['step'], 'label_available_step': row['label_available_step'],
                   'label': row['label'], 'probability': test_scores[row['id']]} for row in test]
    (output / 'test_predictions.json').write_text(json.dumps(predictions, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--seed', type=int, default=17)
    parser.add_argument('--epochs', type=int, default=40)
    parser.add_argument('--hidden', type=int, default=32)
    args = parser.parse_args()
    result = train(args.data, args.output, seed=args.seed, epochs=args.epochs, hidden=args.hidden)
    print(json.dumps({'training_support': result['training_support'], 'test': result['test']}, indent=2))
