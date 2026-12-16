"""Reconcile the submitted checkpoint and new report claims with saved outputs.

No model is loaded and no generated code is executed. Pass the directory holding
the original JSONL files copied from the cited Kuma paths.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

from experiments.report.build_figures import SUBSETS, validate
from scripts.pt26_tinygsm_filter import numbers, program_result

ROOT = Path(__file__).resolve().parents[2]
REMOTE = Path('/scratch/amoussi/cs433-llm')


def read_rows(path):
    rows = [json.loads(line) for line in path.read_bytes().splitlines()]
    assert len(rows) == 638 and len({r['id'] for r in rows}) == 638
    return {row['id']: row for row in rows}


def audit(outputs):
    evidence = json.loads((ROOT/'experiments/report/colleague_evidence_20261216.json').read_text())['files']
    official = {}
    for path, entry in evidence.items():
        metric = entry['value']
        if metric.get('summary', {}).get('num_problems') != 638:
            continue
        validate(metric)
        official[path] = {
            'score_percent': 100*metric['summary']['final_score'],
            'counts': [round(metric['summary']['subsets'][s]['accuracy']*metric['summary']['subsets'][s]['n']) for s in SUBSETS],
            'budget_percent': 100*metric['budget']['fraction_of_budget'],
            'source_sha256': entry['sha256'],
        }
    output_hashes = {}
    for path in sorted(outputs.rglob('*_outputs.jsonl')):
        remote = str(REMOTE/path.relative_to(outputs)).replace('_outputs.jsonl', '.json')
        assert remote in evidence, remote
        rows = read_rows(path)
        counts = Counter(r['family']+'/'+r['subset'] for r in rows.values() if r['correct'])
        assert [counts[s] for s in SUBSETS] == official[remote]['counts'], remote
        output_hashes[str(path.relative_to(outputs))] = hashlib.sha256(path.read_bytes()).hexdigest()

    for path in sorted(outputs.rglob('short_rl*.jsonl')):
        relative = path.relative_to(outputs)
        attempt = relative.parts[1]
        index = evidence[str(REMOTE/'attempts'/attempt/'artifacts.json')]['value']
        recorded = index['metrics/'+path.name]
        data = path.read_bytes()
        assert len(data) == recorded['bytes']
        assert hashlib.sha256(data).hexdigest() == recorded['sha256']
        output_hashes[str(relative)] = recorded['sha256']

    # The selected file is the original end-to-end rebuild, not the best
    # exploratory checkpoint. Check the directly recorded four-stage ledger.
    selected = evidence[str(REMOTE/'final-rebuild-01/submission/policy/meta_000441.json')]['value']
    ledger = selected['compute_ledger']
    assert [s['stage'] for s in ledger['stages']] == ['base_train', 'sft', 'sft', 'rl']
    assert [s['step'] for s in ledger['stages']] == [5176, 768, 60, 441]
    assert abs(sum(s['flops'] for s in ledger['stages'])-ledger['train_flops']) < 512
    assert ledger['train_flops'] == 2.4357087318979425e18

    # Check averaged-model metadata against its official metric and measure
    # duplicate prefixes in the nine-checkpoint trajectory ledger.
    averages = {}
    for path, entry in evidence.items():
        meta = entry['value']
        if not path.endswith('/meta_000000.json') or '/diag/' not in path:
            continue
        folder = Path(path).parent
        metric = evidence[str(folder.parent/(folder.name+'-eval.json'))]['value']
        assert abs(meta['compute_ledger']['train_flops']-metric['budget']['total_flops']) < 2048
        prefixes = {}
        for stage in meta['compute_ledger']['stages']:
            key = (stage['stage'], stage.get('model_tag'), stage.get('run'))
            prefixes[key] = max(prefixes.get(key, 0), stage['flops'])
        averages[str(folder)] = {
            'ingredients': len(meta['soup']['ingredients']),
            'recorded_flops': meta['compute_ledger']['train_flops'],
            'maximum_prefix_flops': sum(prefixes.values()),
        }

    # Reproduce the added error counts with explicit, descriptive rules.
    problems = {r['id']: r for n in ['math_val.jsonl', 'code_val.jsonl']
                for r in map(json.loads, (ROOT/'data/val'/n).read_text().splitlines())}
    folder = outputs/'attempts/20261213-pretraining-pt25-combine-f1-a01/metrics'
    scored = read_rows(folder/'short_rl_outputs.jsonl')
    raw = read_rows(folder/'short_rl_raw.jsonl')
    assert set(raw) == set(scored) == set(problems)
    categories = Counter()
    examples = []
    for row in scored.values():
        if row['subset'] != 'python_math':
            continue
        question = problems[row['id']]['question']
        if re.search(r'\bhad some\b', question, re.I) and re.search(r'\bnow\b', question, re.I):
            kind = 'start'
        elif re.search(r'How many did', question, re.I):
            kind = 'change'
        else:
            kind = 'other'
        categories[kind+'_total'] += 1
        if not row['correct']:
            categories[kind+'_wrong'] += 1
            if kind != 'other':
                values = numbers(question.split('\n')[-1])
                result = program_result(row['extracted'])
                if len(values) == 2 and result is not None and any(
                        abs(result-v) < 1e-6 for v in [sum(values), values[0]-values[1], values[1]-values[0]]):
                    categories['wrong_binary_sum_or_difference'] += 1
                    examples.append(row['id'])
    assert categories == Counter(start_total=39, start_wrong=28, change_total=51,
                                 change_wrong=21, other_total=110, other_wrong=15,
                                 wrong_binary_sum_or_difference=43)
    caps = [raw[r['id']] for r in scored.values() if r['subset'] == 'mbpp_easy'
            and not r['correct'] and raw[r['id']]['inferred_stop_reason'] == 'token_limit']
    spaces = [r for r in caps if re.search(r' {65,}', r['raw_text'])]
    immediate = [r for r in spaces if re.search(r'def [^\n]+:\n {65,}', r['raw_text'])]
    assert (len(caps), len(spaces), len(immediate)) == (20, 17, 16)
    return {
        'official_metrics_checked': official,
        'saved_output_hashes': output_hashes,
        'submitted_step': 441,
        'submitted_flops': ledger['train_flops'],
        'submitted_budget_percent': ledger['train_flops']/3e18*100,
        'averaged_ledgers': averages,
        'python_question_patterns': dict(categories),
        'wrong_binary_case_ids': examples,
        'mbpp_limits': {'token_limit': len(caps), 'long_space_run': len(spaces),
                        'space_run_immediately_after_signature': len(immediate)},
        'limitations': 'Read-only evidence reconciliation. No new inference, no training-variance estimate, no independent scientific sign-off. PT17/forced-call raw evidence remains unavailable.',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('outputs', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    args.out.write_text(json.dumps(audit(args.outputs), indent=2)+'\n')


if __name__ == '__main__':
    main()
