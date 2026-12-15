"""Recompute the reported matched PT20/PT22/PT25 comparisons from Kuma archives."""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import random


def outputs(run, stem):
    path = run / 'metrics' / f'{stem}_outputs.jsonl'
    raw = path.read_bytes()
    with path.open() as stream:
        rows = [json.loads(line) for line in stream]
    if len(rows) != 638 or len({row['id'] for row in rows}) != 638:
        raise ValueError(f'Expected a complete, unique set of problems in {path}')
    digest = hashlib.sha256(raw).hexdigest()
    index = json.loads((run / 'artifacts.json').read_text())
    if index[str(path.relative_to(run))] != {'bytes': len(raw), 'sha256': digest}:
        raise ValueError(f'Artifact hash does not match {path}')
    return {row['id']: row for row in rows}, digest


def percentile_interval(samples):
    """Nearest-rank 95% interval, preserving the original 10k-sample endpoints."""
    if len(samples) < 40:
        raise ValueError('At least 40 bootstrap samples are required')
    samples = sorted(samples)
    return [samples[math.ceil(.025 * len(samples)) - 1],
            samples[math.ceil(.975 * len(samples)) - 1]]


def compare(before, after, n_resamples=10_000):
    if not isinstance(n_resamples, int) or isinstance(n_resamples, bool) or n_resamples < 40:
        raise ValueError('n_resamples must be an integer of at least 40')
    left, left_hash = outputs(*before)
    right, right_hash = outputs(*after)
    if left.keys() != right.keys():
        raise ValueError('The evaluations contain different problem IDs')
    groups = defaultdict(list)
    for key, row in sorted(left.items()):
        other = right[key]
        if row['subset'] != other['subset']:
            raise ValueError(f'Task membership drift for {key}')
        groups[row['subset']].append(int(other['correct']) - int(row['correct']))
    if sorted(map(len, groups.values())) != [91, 147, 200, 200]:
        raise ValueError('Unexpected official subset sizes')
    populations = []
    for group in groups.values():
        outcomes = sorted(Counter(group).items())
        populations.append(([d for d, _ in outcomes], [n for _, n in outcomes], len(group)))
    rng = random.Random(0)
    samples = sorted(25 * sum(sum(rng.choices(outcomes, weights=counts, k=size)) / size
                              for outcomes, counts, size in populations)
                     for _ in range(n_resamples))
    return {
        'before': f'{before[0].name}/{before[1]}', 'after': f'{after[0].name}/{after[1]}',
        'output_sha256': [left_hash, right_hash],
        'subset_net_correct': {subset: sum(group) for subset, group in groups.items()},
        'delta_pp': 25 * sum(sum(group) / len(group) for group in groups.values()),
        'conditional95_pp': percentile_interval(samples), 'seed': 0, 'n_resamples': n_resamples,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path, help='directory holding the original execution records')
    parser.add_argument('--matched-gsm', action='store_true', help='also compare the canonical-split finishing study')
    args = parser.parse_args()
    result = {}
    for realization in ('f1', 'f1r'):
        direct = args.root / f'20261213-pretraining-pt20-rl-{realization}-a01'
        general = args.root / f'20261213-pretraining-pt22-finish-rl-{realization}-a01'
        short = args.root / f'20261213-pretraining-pt25-combine-{realization}-a01'
        comparisons = {
            'finish_effect_before_rl': ((general, 'fin_60'), (short, 'short_fin')),
            'finish_vs_direct_rl': ((direct, 'final'), (short, 'short_rl')),
            'rl_after_finish': ((short, 'short_fin'), (short, 'short_rl')),
            'short_vs_general_after_rl': ((general, 'rl_60'), (short, 'short_rl')),
        }
        for label, (before, after) in comparisons.items():
            result[f'{realization}:{label}'] = compare(before, after)
    if args.matched_gsm:
        short = args.root / '20261214-vagrawal-gsm-short-a02'
        general = args.root / '20261214-vagrawal-gsm-general-a02'
        for stage in ('short_fin', 'short_rl'):
            result['matched_gsm:' + stage] = compare((general, stage), (short, stage))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
