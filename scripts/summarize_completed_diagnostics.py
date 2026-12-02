"""Summarize hash-checked inference diagnostics; never execute or repair programs.

Raw generations stay outside Git. Intermediate checkpoint comparisons are
secondary diagnostics, not independent training replicates or new selections.
"""
import argparse
from collections import Counter
import json
from pathlib import Path

from scripts.experiments import ROOT, digest


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--metrics', required=True)
    p.add_argument('--summary', required=True)
    p.add_argument('--out', required=True)
    a = p.parse_args()
    metrics, out = Path(a.metrics), Path(a.out)
    out.mkdir(parents=True, exist_ok=False)
    verification = json.loads((metrics / 'merged_input_verification.json').read_text())
    assert verification['new_execution_status'] == 'executed'
    assert not verification['allow_partial'] and verification['code_rows'] == 1455
    # Recheck the actual inputs, including the original combined code diagnostics.
    for item in verification['checked']:
        assert digest(Path(item['archive']) / item['path']) == item['sha256']
    summary = json.loads(Path(a.summary).read_text())
    assert summary['state'] == 'full raw diagnostics available'
    labels = ['webmathcode', 'scale85', 'basicfilter', 'sft384', 'sft768']
    overview = {}
    for label in labels:
        source = summary['models'][label]
        assert source['raw_capture_count'] == 638
        assert source['raw_replay_correctness_flips'] == 0
        alignment = json.loads((metrics / (label + '_alignment.json')).read_text())
        assert alignment['count'] == 638
        assert not alignment['output_drift_ids'] and not alignment['correctness_flip_ids']
        subsets = source['subsets']
        overview[label] = dict(
            token_limit_total=sum(v.get('raw_stop/token_limit', 0) for v in subsets.values()),
            failed_token_limit_total=sum(v.get('original_failures_with_raw_token_limit', 0) for v in subsets.values()),
            gsm_calculator_output=subsets['gsm8k_easy'].get('raw_calculator_output', 0),
            gsm_answer_marker=subsets['gsm8k_easy'].get('raw_hash_answer_marker', 0),
            math_no_extractable_number=sum(v.get('raw_no_extractable_number', 0) for k, v in subsets.items() if k in ['arithmetic', 'gsm8k_easy']),
            code_fences=sum(v.get('raw_code_fence', 0) for k, v in subsets.items() if k in ['python_math', 'mbpp_easy']),
            execution={},
        )
        for subset in ['python_math', 'mbpp_easy']:
            v = subsets[subset]
            assert v['execution_drift'] == 0
            errors = {k.split('/', 1)[1]: n for k, n in v.items() if k.startswith('full_execution/')}
            assert sum(errors.values()) == v['n']
            overview[label]['execution'][subset] = dict(
                passed=errors.get('pass', 0),
                syntax=errors.get('SyntaxError', 0) + errors.get('IndentationError', 0),
                wrong_result=errors.get('AssertionError', 0),
                other_runtime=sum(n for e, n in errors.items() if e not in ['pass', 'SyntaxError', 'IndentationError', 'AssertionError']),
                errors=errors,
                visible_pass=v.get('visible_test_pass'),
                visible_pass_full_fail=v.get('visible_pass_full_fail'),
            )
    suite = [json.loads(l) for f in sorted((ROOT / 'data/val').glob('*.jsonl')) for l in f.read_text().splitlines() if l.strip()]
    suite_ids = {r['id'] for r in suite}
    curves = {}
    for name in ['checkpoint_sft384_s200', 'sft384', 'checkpoint_sft768_s200', 'checkpoint_sft768_s400', 'checkpoint_sft768_s600', 'sft768']:
        result = json.loads((metrics / (name + '.json')).read_text())
        rows = [json.loads(l) for l in (metrics / (name + '_outputs.jsonl')).read_text().splitlines()]
        assert len(rows) == 638 and {r['id'] for r in rows} == suite_ids
        n, wins = Counter(), Counter()
        for row in rows:
            key = row['family'] + '/' + row['subset']
            n[key] += 1
            wins[key] += bool(row['correct'])
        for key, value in result['summary']['subsets'].items():
            assert value['n'] == n[key]
            assert abs(value['accuracy'] - wins[key] / n[key]) < 1e-12
        assert abs(result['summary']['final_score'] - sum(wins[k] / n[k] for k in n) / 4) < 1e-12
        curves[name] = dict(final_percent=100 * result['summary']['final_score'], correct=dict(wins), n=dict(n), evaluation_config=result['config'])
    assert all(v['evaluation_config'] == curves['sft768']['evaluation_config'] for v in curves.values())
    result = dict(overview=overview, checkpoint_curve=curves,
                  verification=verification,
                  limits='Fixed-checkpoint replays; no training replicates. Exception labels do not identify unique cognitive causes. Visible/full tests are unchanged official diagnostics; no repaired scoring. Intermediate checkpoints are secondary, with original final selections preserved.',
                  review_status='awaiting independent scientific review')
    (out / 'completed_diagnostics.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(dict(overview=overview, checkpoint_curve=curves), indent=2))


if __name__ == '__main__':
    main()
