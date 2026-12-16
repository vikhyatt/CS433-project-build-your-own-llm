"""Recompute matched post-training comparisons from indexed saved outputs."""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import random


def indexed_rows(run, filename):
    path = run / 'metrics' / filename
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


def outputs(run, stem):
    return indexed_rows(run, f'{stem}_outputs.jsonl')


def analyze_confirmation(root):
    """Read only saved outputs for the six predeclared confirmation children."""
    repository = Path(__file__).resolve().parents[2]
    records = repository / 'experiments/records'
    before = {arm: root / f'20261214-vagrawal-gsm-{arm}-a02'
              for arm in ('short', 'general')}
    runs = {kind: {arm: root / f'20261215-vagrawal-{kind}-{arm}-{attempt}'
                   for arm in ('short', 'general')}
            for kind, attempt in [('confirm', 'a02'), ('dose10', 'a02'), ('finish120', 'a01')]}
    pairs = {}
    for stage in ('short_fin', 'short_rl'):
        pairs[f'f1r_selection:{stage}'] = compare(
            (runs['confirm']['general'], stage), (runs['confirm']['short'], stage))
    pairs['f1_selection:rl10'] = compare(
        (runs['dose10']['general'], 'short_rl'), (runs['dose10']['short'], 'short_rl'))
    for arm in ('short', 'general'):
        pairs[f'rl10_minus_rl20:{arm}'] = compare(
            (before[arm], 'short_rl'), (runs['dose10'][arm], 'short_rl'))
        pairs[f'finish120_minus_finish60:{arm}'] = compare(
            (before[arm], 'short_fin'), (runs['finish120'][arm], 'finish120'))
        pairs[f'rl_after120_minus_rl_after60:{arm}'] = compare(
            (before[arm], 'short_rl'), (runs['finish120'][arm], 'short_rl'))
    for stage in ('finish120', 'short_rl'):
        pairs[f'f1_selection:{stage}_at120'] = compare(
            (runs['finish120']['general'], stage), (runs['finish120']['short'], stage))

    source_hashes, endpoints, new_stages = {}, {}, {}
    for directory in before.values():
        relative = f'experiments/records/{directory.name}/artifacts.json'
        data = (repository / relative).read_bytes()
        if (directory / 'artifacts.json').read_bytes() != data:
            raise ValueError('Original comparison archive index differs from committed evidence')
        source_hashes[relative] = hashlib.sha256(data).hexdigest()
    design = json.loads((repository / 'experiments/final_handoff/ablation_status_20261216.json').read_text())
    for name, entry in sorted(design.items()):
        directory = root / name
        index_bytes = (records / name / 'artifacts.json').read_bytes()
        if (directory / 'artifacts.json').read_bytes() != index_bytes:
            raise ValueError(f'Archive index differs from committed evidence: {name}')
        source_hashes[f'experiments/records/{name}/artifacts.json'] = hashlib.sha256(index_bytes).hexdigest()
        model_path = entry['selected_rl']['archive_path']
        meta_path = records / name / model_path.replace('/model_', '/meta_').replace('.pt', '.json')
        meta = json.loads(meta_path.read_text())
        source_hashes[str(meta_path.relative_to(repository))] = hashlib.sha256(meta_path.read_bytes()).hexdigest()
        stages = meta['compute_ledger']['stages']
        if len(stages) != 4:
            raise ValueError(f'Expected PT, broad SFT, finishing and RL ancestry: {name}')
        if '-confirm-' not in name:
            arm = 'general' if '-general-' in name else 'short'
            step = 60 if '-dose10-' in name else 120
            original = records / before[arm].name / 'base/chatsft_checkpoints'
            original = original / f'{before[arm].name}-short' / f'meta_{step:06d}.json'
            data = original.read_bytes()
            source_hashes[str(original.relative_to(repository))] = hashlib.sha256(data).hexdigest()
            parent = json.loads(data)['compute_ledger']['stages']
            if stages[:-1] != parent:
                raise ValueError('Dose/duration child ancestry differs from its exact saved parent')
        new_stages[stages[-1]['uid']] = stages[-1]['flops']
        if '-confirm-' in name:
            finishing = list((records / name / 'base/chatsft_checkpoints').glob(f'{name}-short/meta_000120.json'))
            if len(finishing) != 1:
                raise ValueError('Missing executed120-step finishing ledger')
            data = finishing[0].read_bytes()
            source_hashes[str(finishing[0].relative_to(repository))] = hashlib.sha256(data).hexdigest()
            stage = json.loads(data)['compute_ledger']['stages'][-1]
            # Native saves assign a fresh UID to each prefix. The run, data,
            # parent and exact doubled work identify the same120-step trajectory.
            same = ['stage', 'run', 'model_tag', 'mixture', 'parent', 'data']
            if (any(stage.get(key) != stages[-2].get(key) for key in same)
                    or stage['step'] != 120 or stages[-2]['step'] != 60
                    or stage['tokens'] != 2 * stages[-2]['tokens']
                    or stage['flops'] != 2 * stages[-2]['flops']):
                raise ValueError('Finishing60/120 trajectory identity mismatch')
            new_stages[stage['uid']] = stage['flops']
        for endpoint in entry['metrics']:
            stem = Path(endpoint['metric']).stem
            scored, scored_hash = outputs(directory, stem)
            traces, trace_hash = indexed_rows(directory, f'{stem}_raw.jsonl')
            if scored.keys() != traces.keys():
                raise ValueError(f'Raw/scored problem IDs differ: {name}/{stem}')
            counts = {s: sum(row['correct'] for row in scored.values() if row['subset'] == s)
                      for s in ('arithmetic', 'gsm8k_easy', 'python_math', 'mbpp_easy')}
            if list(counts.values()) != [endpoint['counts'][key] for key in 'AGPM']:
                raise ValueError(f'Raw correctness counts differ from metric payload: {name}/{stem}')
            tools = {}
            for subset, size in [('arithmetic', 200), ('gsm8k_easy', 147)]:
                rows = [row for row in scored.values() if row['subset'] == subset]
                if len(rows) != size:
                    raise ValueError('Incorrect task size')
                called = {row['id'] for row in rows if 32764 in traces[row['id']]['completion_token_ids']}
                tools[subset] = {'n': size, 'with_calculator': len(called),
                    'correct_with_calculator': sum(row['correct'] for row in rows if row['id'] in called),
                    'correct_without_calculator': sum(row['correct'] for row in rows if row['id'] not in called)}
            endpoints[f'{name}/{stem}'] = {
                'score_percent': endpoint['score_percent'], 'counts': counts, 'tools': tools,
                'output_sha256': scored_hash, 'raw_sha256': trace_hash,
                'ancestor_uids': [stage['uid'] for stage in stages[:-1]],
                'model_config': meta['model_config']}

    # Every new child shares PT; confirmation alone uses the second broad-SFT realization.
    uids = {key: value['ancestor_uids'] for key, value in endpoints.items()}
    if len({values[0] for values in uids.values()}) != 1:
        raise ValueError('Unexpected pretraining ancestry difference')
    broad = {kind: {values[1] for key, values in uids.items() if f'-{kind}-' in key}
             for kind in runs}
    if any(len(values) != 1 for values in broad.values()) or broad['dose10'] != broad['finish120'] or broad['confirm'] == broad['dose10']:
        raise ValueError('Unexpected broad-SFT ancestry difference')
    if len({json.dumps(value['model_config'], sort_keys=True) for value in endpoints.values()}) != 1:
        raise ValueError('Architecture drift in confirmation cohort')
    return {'comparisons': pairs, 'endpoints': endpoints, 'source_sha256': source_hashes,
            'new_policy_stages': new_stages, 'additional_exploration_flops': sum(new_stages.values()),
            'scope': 'Fixed-checkpoint paired bootstrap,10k resamples,seed0; pointwise intervals, no training variance or multiple-comparison correction.',
            'ancestry': 'All share PT; confirmation uses F1r broad SFT, dose/duration use F1. No candidate promotion.'}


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
    parser.add_argument('--confirmation', action='store_true', help='analyze the completed six-arm confirmation cohort only')
    args = parser.parse_args()
    if args.confirmation:
        print(json.dumps(analyze_confirmation(args.root), indent=2))
        return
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
