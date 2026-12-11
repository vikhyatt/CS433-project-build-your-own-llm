"""Admission, official evaluation and tool-use metrics around the unchanged native RL stage (campaign 4).

Generalizes scripts/rl_study.py (which stays unchanged and pinned to its own study) to a study spec that names its
own parent SFT checkpoint and full lineage. Nothing here changes chat_rl, rewards, sampling, the solver or scoring.

  admit            before chat_rl: fixed-file identity, parent weights/meta hashes, full ledger lineage, tokenizer,
                   RL problem fingerprints/specs/exclusions, frozen chat_rl arguments, planned cumulative budget.
  evaluate-parent  official evaluation of the parent SFT checkpoint (through the pass-through raw capture).
  evaluate         final-checkpoint ledger validation, then the official evaluation (raw capture).
  metrics          per-subset calculator calls, call/correct overlap, lengths, 512-limit hits, MBPP shortcut flags.
"""
import argparse
import json
import math
from pathlib import Path
import subprocess
import sys

from scripts.experiments import ROOT, digest, tree_hash
from scripts.rl_study import read, write, validate_final
from scripts.sft_scale_study import TOK_HASH

SPEC = ROOT / 'configs/studies/20261210-achkrou-rl-pt10f1-v1.json'
PYTHON_START, PYTHON_END = 32764, 32765
SUBSETS = ['math/arithmetic', 'math/gsm8k_easy', 'code/python_math', 'code/mbpp_easy']


def plan_for(spec, arm):
    plan = json.loads(json.dumps(spec['parent_plan']))
    a = spec['arms'][arm]
    plan['train'].append(dict(model='policy', stage='rl', math_tokens=a['math_tokens'], code_tokens=a['code_tokens']))
    return plan


def expected_rl_args(spec, arm):
    a = spec['arms'][arm]
    return ['--source=sft', f'--model-tag={spec["parent"]}', f'--model-step={spec["parent_step"]}',
            '--output-tag={run_id}', f'--math-tokens={a["math_tokens"]}', f'--code-tokens={a["code_tokens"]}',
            '--save-every=100', '--run={run_id}-rl', '--device-type=cuda']


def validate_training_args(args, spec, arm):
    if args != expected_rl_args(spec, arm):
        raise ValueError('Native RL arguments differ from the frozen study arm')


def domains(spec, arm):
    a = spec['arms'][arm]
    return [s for d, srcs in (('math', ['gsm8k']), ('code', ['tinygsm', 'mbpp'])) if a[d + '_tokens'] > 0 for s in srcs]


def check_fixed_files(spec):
    ref = read(ROOT / spec['fixed_file_reference']['record'] / 'source_hashes.json')
    record = read(ROOT / spec['fixed_file_reference']['record'] / 'run.json')
    if record['status'] != 'executed':
        raise ValueError('Reference native-RL smoke did not execute')
    for name in spec['fixed_file_reference']['files']:
        if digest(ROOT / name) != ref[name]:
            raise ValueError(f'Fixed file differs from the executed native-RL smoke: {name}')


def check_parent_lineage(meta, spec):
    """The parent's ledger must be exactly PT10-F1 pretraining followed by the control SFT768."""
    lin = spec['parent_lineage']
    ledger = meta['compute_ledger']
    stages = ledger['stages']
    if [s['stage'] for s in stages] != lin['stages']:
        raise ValueError('Parent ledger stages differ')
    base, sft = stages
    if (base['uid'] != lin['base_uid'] or base['model_tag'] != lin['base_model_tag'] or base['step'] != lin['base_step']
            or base.get('init_from') != lin['base_init_from']):
        raise ValueError('Parent pretraining lineage differs')
    if (sft['parent'] != lin['sft_parent'] or sft['mixture'] != lin['sft_mixture'] or sft['step'] != lin['sft_step']
            or sft['model_tag'] != spec['parent'] or sft['data']['sft'] != lin['sft_data']):
        raise ValueError('Parent SFT lineage differs')
    total = base['flops'] + sft['flops']
    if not (math.isclose(ledger['train_flops'], total, rel_tol=1e-12)
            and math.isclose(ledger['train_flops'], lin['train_flops'], rel_tol=1e-12)):
        raise ValueError('Parent ledger total differs')


def parent_dir(base, spec):
    return Path(base) / 'chatsft_checkpoints' / spec['parent']


def admit(run_dir, arm, spec_path=SPEC):
    from nanochat.common import get_base_dir
    from nanochat.datapipe import fingerprints, read_manifest, exclude_signature
    from nanochat import rl
    from scripts.plan_budget import build_model, cost
    spec = read(spec_path)
    if arm not in spec['arms']:
        raise ValueError(f'Unknown arm {arm}')
    run, base = Path(run_dir), Path(get_base_dir())
    check_fixed_files(spec)
    if tree_hash(base / 'tokenizer') != TOK_HASH:
        raise ValueError('Fixed tokenizer differs')
    step = spec['parent_step']
    pdir = parent_dir(base, spec)
    if digest(pdir / f'model_{step:06d}.pt') != spec['parent_sha256']:
        raise ValueError('Parent weights differ')
    if digest(pdir / f'meta_{step:06d}.json') != spec['parent_meta_sha256']:
        raise ValueError('Parent metadata differs')
    meta = read(pdir / f'meta_{step:06d}.json')
    check_parent_lineage(meta, spec)
    model = build_model(spec['parent_plan']['models']['policy'])
    if model.config.__dict__ != meta['model_config']:
        raise ValueError('Actual parent geometry differs from budget plan')
    inherited = cost(spec['parent_plan'])['total']
    if not math.isclose(inherited, meta['compute_ledger']['train_flops'], rel_tol=1e-12):
        raise ValueError('Parent budget plan differs from its ledger')
    recipe = read(run / 'recipe.json')
    native = [s for s in recipe['stages'] if s['module'] == 'scripts.chat_rl']
    if len(native) != 1:
        raise ValueError('Require exactly one native RL stage')
    validate_training_args(native[0]['args'], spec, arm)
    sources = domains(spec, arm)
    fps = fingerprints(sources, 'rl')
    for source in sources:
        manifest = read_manifest(source, 'rl')
        if (manifest['spec'] != rl.PROBLEM_SOURCES[source]
                or manifest['decontamination'].get('exclude') != exclude_signature(rl.excluded_problems(source))):
            raise ValueError('Fixed RL catalog/exclusions differ')
        if fps[source] != spec['rl_data_fingerprints'][source]:
            raise ValueError(f'RL problem fingerprint differs: {source}')
    plan = plan_for(spec, arm)
    total = cost(plan)['total']
    if total >= 3e18:
        raise ValueError('Nominal cumulative budget exceeded')
    write(run / 'metrics/budget_plan.json', plan)
    write(run / 'metrics/rl_admission.json', dict(
        arm=arm, spec=str(Path(spec_path).relative_to(ROOT)), spec_sha256=digest(spec_path),
        parent=spec['parent'], parent_step=step, parent_sha256=spec['parent_sha256'],
        parent_lineage=meta['compute_ledger'], inherited_flops=inherited, planned_total_flops=total,
        fraction_of_budget=total / 3e18, rl_source_fingerprints=fps, tokenizer=TOK_HASH,
        fixed_files_match=spec['fixed_file_reference'],
        limits='Native rewards, sampler and optimizer unchanged. Planned RL cost is an estimate; the ledger is authoritative.'))


def capture(model, stem, reference=None):
    cmd = [sys.executable, '-m', 'scripts.capture_eval', f'--model={model}', f'--stem={stem}']
    if reference:
        cmd.append(f'--reference={reference}')
    subprocess.run(cmd, check=True)
    result = read(f'{stem}.json')
    if result['summary']['num_problems'] != 638 or result['budget']['total_flops'] > 3e18:
        raise ValueError('Incomplete official evaluation or invalid budget')
    return result


def evaluate_parent(run_dir, reference=None, spec_path=SPEC):
    from nanochat.common import get_base_dir
    spec = read(spec_path)
    pdir = parent_dir(get_base_dir(), spec)
    if digest(pdir / f'model_{spec["parent_step"]:06d}.pt') != spec['parent_sha256']:
        raise ValueError('Parent weights differ')
    capture(f'sft:{spec["parent"]}:{spec["parent_step"]}', Path(run_dir) / 'metrics/parent', reference)


def evaluate(run_dir, arm, spec_path=SPEC):
    from nanochat.common import get_base_dir
    spec = read(spec_path)
    run, base = Path(run_dir), Path(get_base_dir())
    tag = read(run / 'run.json')['id']
    directory = base / 'chatrl_checkpoints' / tag
    files = sorted(directory.glob('meta_[0-9]*.json'))
    if not files:
        raise ValueError('No completed RL checkpoint')
    path = max(files, key=lambda p: int(p.stem.split('_')[-1]))
    meta = read(path)
    parent = read(parent_dir(base, spec) / f'meta_{spec["parent_step"]:06d}.json')
    validate_final(meta, parent, spec['arms'][arm])
    step = int(path.stem.split('_')[-1])
    write(run / 'metrics/selected_checkpoint.json', dict(
        step=step, sha256=digest(directory / f'model_{step:06d}.pt'), meta_sha256=digest(path), model=str(directory),
        compute_ledger=meta['compute_ledger'],
        selection_rule='Final native budget-exhaustion checkpoint; no validation-based reselection.'))
    capture(f'rl:{tag}:{step}', run / 'metrics/final')


def tool_metrics(raw_rows, output_rows):
    """Per-subset calculator use from raw completions joined with official correctness."""
    outputs = {r['id']: r for r in output_rows}
    if {r['id'] for r in raw_rows} != set(outputs):
        raise ValueError('Raw and official outputs cover different problems')
    result = {}
    for key in SUBSETS:
        rows = [r for r in raw_rows if f"{outputs[r['id']]['family']}/{outputs[r['id']]['subset']}" == key]
        calls = [r['completion_token_ids'].count(PYTHON_START) for r in rows]
        with_call = [r for r, c in zip(rows, calls) if c > 0]
        n = len(rows)
        result[key] = dict(
            n=n, correct=sum(outputs[r['id']]['correct'] for r in rows),
            tool_calls=sum(calls), outputs_with_call=len(with_call),
            correct_with_call=sum(outputs[r['id']]['correct'] for r in with_call),
            share_correct_with_call=(sum(outputs[r['id']]['correct'] for r in with_call) / len(with_call)) if with_call else None,
            unclosed_calls=sum(max(0, r['completion_token_ids'].count(PYTHON_START) - r['completion_token_ids'].count(PYTHON_END)) for r in rows),
            mean_completion_tokens=sum(r['completion_tokens'] for r in rows) / n if n else None,
            token_limit_hits=sum(r['inferred_stop_reason'] == 'token_limit' for r in rows))
    return result


def metrics(run_dir, prefixes):
    run = Path(run_dir)
    report = {}
    for prefix in prefixes:
        stem = run / 'metrics' / prefix
        raw = [json.loads(l) for l in Path(f'{stem}_raw.jsonl').read_text().splitlines() if l.strip()]
        out = [json.loads(l) for l in Path(f'{stem}_outputs.jsonl').read_text().splitlines() if l.strip()]
        summary = read(f'{stem}.json')['summary']
        report[prefix] = dict(final_score=summary['final_score'], families=summary['families'],
                              subsets=summary['subsets'], tools=tool_metrics(raw, out),
                              raw_sha256=digest(f'{stem}_raw.jsonl'), outputs_sha256=digest(f'{stem}_outputs.jsonl'))
    write(run / 'metrics/tool_metrics.json', dict(models=report, limits=(
        'Calculator calls counted as <|python_start|> tokens in the raw greedy completions of the unmodified official '
        'solver; a call is not proof the calculator result was used. Correctness is the official decision.')))
    subprocess.run([sys.executable, '-m', 'scripts.audit_rl_visible_answers', '--out', str(run / 'metrics/mbpp_shortcut_audit.json')]
                   + [f'--outputs={p}={run}/metrics/{p}_outputs.jsonl' for p in prefixes], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for name in ['admit', 'evaluate']:
        sub = commands.add_parser(name)
        sub.add_argument('--run-dir', required=True)
        sub.add_argument('--arm', required=True)
        sub.add_argument('--spec', default=str(SPEC.relative_to(ROOT)), help='study spec, relative to the repo (default: campaign 4)')
    sub = commands.add_parser('evaluate-parent')
    sub.add_argument('--run-dir', required=True)
    sub.add_argument('--reference')
    sub = commands.add_parser('metrics')
    sub.add_argument('--run-dir', required=True)
    sub.add_argument('--prefix', action='append', required=True)
    args = parser.parse_args()
    if args.command == 'admit':
        admit(args.run_dir, args.arm, ROOT / args.spec)
    elif args.command == 'evaluate':
        evaluate(args.run_dir, args.arm, ROOT / args.spec)
    elif args.command == 'evaluate-parent':
        evaluate_parent(args.run_dir, args.reference)
    else:
        metrics(args.run_dir, args.prefix)


if __name__ == '__main__':
    main()
