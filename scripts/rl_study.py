"""Admission, smoke and final-checkpoint evaluation around the unchanged native RL stage."""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import sys

from scripts.experiments import ROOT, digest, tree_hash
from scripts.sft_followup_study import assert_native_sources
from scripts.sft_scale_study import TOK_HASH

SPEC = ROOT / 'configs/studies/20261205-native-rl-v1.json'


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def plan_for(spec, design):
    plan = json.loads(json.dumps(spec['parent_plan']))
    arm = spec['arms'][design]
    plan['train'].append(dict(model='policy', stage='rl',
                             math_tokens=arm['math_tokens'], code_tokens=arm['code_tokens']))
    return plan


def validate_training_args(args, spec, design):
    arm = spec['arms'][design]
    expected = [f'--source=sft', f'--model-tag={spec["parent"]}', '--model-step=768',
                '--output-tag={run_id}', f'--math-tokens={arm["math_tokens"]}',
                f'--code-tokens={arm["code_tokens"]}', '--save-every=100',
                '--run={run_id}-rl', '--device-type=cuda']
    if args != expected:
        raise ValueError('Native RL arguments differ from the frozen study')


def admit(run_dir, design):
    from nanochat.common import get_base_dir
    from nanochat.datapipe import fingerprints, read_manifest, exclude_signature
    from nanochat import rl
    from scripts.plan_budget import build_model, cost
    assert_native_sources()
    spec = read(SPEC)
    run = Path(run_dir)
    base = Path(get_base_dir())
    if tree_hash(base / 'tokenizer') != TOK_HASH:
        raise ValueError('Fixed tokenizer differs')
    parent = base / 'chatsft_checkpoints' / spec['parent']
    meta = read(parent / 'meta_000768.json')
    if digest(parent / 'model_000768.pt') != spec['parent_sha256']:
        raise ValueError('Parent weights differ')
    model = build_model(spec['parent_plan']['models']['policy'])
    if model.config.__dict__ != meta['model_config']:
        raise ValueError('Actual parent geometry differs from budget plan')
    inherited = cost(spec['parent_plan'])['total']
    if not math.isclose(inherited, meta['compute_ledger']['train_flops'], rel_tol=1e-12):
        raise ValueError('Parent budget/ledger differs')
    recipe = read(run / 'recipe.json')
    native = [s for s in recipe['stages'] if s['module'] == 'scripts.chat_rl']
    if len(native) != 1:
        raise ValueError('Require exactly one native RL stage')
    validate_training_args(native[0]['args'], spec, design)
    sources = ['gsm8k'] if spec['arms'][design]['code_tokens'] == 0 else ['gsm8k', 'tinygsm', 'mbpp']
    fps = fingerprints(sources, 'rl')
    for source in sources:
        manifest = read_manifest(source, 'rl')
        if manifest['spec'] != rl.PROBLEM_SOURCES[source] or manifest['decontamination'].get('exclude') != exclude_signature(rl.excluded_problems(source)):
            raise ValueError('Fixed RL catalog/exclusions differ')
    plan = plan_for(spec, design)
    total = cost(plan)['total']
    if total >= 3e18:
        raise ValueError('Nominal cumulative budget exceeded')
    write(run / 'metrics/budget_plan.json', plan)
    write(run / 'metrics/rl_admission.json', dict(design=design, parent_step=768,
          parent_sha256=spec['parent_sha256'], inherited_flops=inherited,
          planned_total_flops=total, fraction_of_budget=total / 3e18,
          source_fingerprints=fps, tokenizer=TOK_HASH,
          limits='Native rewards, sampler and optimizer unchanged; no seen/unseen selection. Estimated RL cost, not actual ledger.'))


def validate_final(meta, parent, arm):
    ledger = meta['compute_ledger']
    inherited = parent['compute_ledger']
    stages = ledger['stages']
    if len(stages) != len(inherited['stages']) + 1 or stages[:-1] != inherited['stages']:
        raise ValueError('RL ancestry changed')
    stage = stages[-1]
    if stage['stage'] != 'rl' or stage['step'] < 1:
        raise ValueError('Missing final RL stage')
    for domain in ['math', 'code']:
        actual = stage[domain + '_tokens']
        target = arm[domain + '_tokens']
        if not math.isfinite(actual) or actual < target or (target == 0 and actual != 0):
            raise ValueError('RL token budget incomplete or unexpected domain')
    if not math.isfinite(stage['flops']) or stage['flops'] <= 0:
        raise ValueError('Invalid RL compute')
    total = inherited['train_flops'] + stage['flops']
    if not math.isclose(ledger['train_flops'], total, rel_tol=1e-12) or total > 3e18:
        raise ValueError('Actual cumulative ledger invalid/over nominal budget')
    if meta['model_config'] != parent['model_config']:
        raise ValueError('RL changed architecture')


def evaluate(run_dir, design):
    from nanochat.common import get_base_dir
    run = Path(run_dir)
    spec = read(SPEC)
    base = Path(get_base_dir())
    tag = read(run / 'run.json')['id']
    directory = base / 'chatrl_checkpoints' / tag
    files = sorted(directory.glob('meta_[0-9]*.json'))
    if not files:
        raise ValueError('No completed RL checkpoint')
    path = max(files, key=lambda p: int(p.stem.split('_')[-1]))
    meta = read(path)
    parent = read(base / 'chatsft_checkpoints' / spec['parent'] / 'meta_000768.json')
    validate_final(meta, parent, spec['arms'][design])
    step = int(path.stem.split('_')[-1])
    weight = directory / f'model_{step:06d}.pt'
    write(run / 'metrics/selected_checkpoint.json', dict(step=step, sha256=digest(weight),
          model=str(directory), compute_ledger=meta['compute_ledger'],
          selection_rule='Final native budget-exhaustion checkpoint; no validation-based reselection.'))
    subprocess.run([sys.executable, '-m', 'scripts.evaluate', f'--model={directory}:{step}',
                    '--suite=data/val', '--families=math,code', '--max-problems=-1',
                    '--batch-size=256', '--device-type=cuda',
                    f'--output={run}/metrics/final.json',
                    f'--save-outputs={run}/metrics/final_outputs.jsonl'], check=True)
    result = read(run / 'metrics/final.json')
    if result['summary']['num_problems'] != 638 or result['budget']['total_flops'] > 3e18:
        raise ValueError('Incomplete official evaluation or invalid actual budget')


def smoke_rl(output):
    import torch
    from nanochat.common import get_base_dir
    from nanochat.gpt import GPT, GPTConfig
    from nanochat import rl
    base = Path(get_base_dir())
    files = list((base / 'chatsft_checkpoints/smoke').glob('meta_*.json'))
    if not files:
        raise ValueError('Provided smoke must finish before native RL smoke')
    meta = read(max(files, key=lambda p: int(p.stem.split('_')[-1])))
    with torch.device('meta'):
        model = GPT(GPTConfig(**meta['model_config']))
    estimate = meta['compute_ledger']['train_flops'] + 200000 * rl.COST_PER_TOKEN * model.estimate_flops()
    if estimate > 3e18:
        raise ValueError('Smoke exceeds nominal budget')
    subprocess.run([sys.executable, '-m', 'scripts.prepare_data', '--rl', '--num-workers=8'], check=True)
    subprocess.run([sys.executable, '-m', 'scripts.chat_rl', '--source=sft', '--model-tag=smoke',
                    '--output-tag=rl-smoke', '--math-tokens=100000', '--code-tokens=100000',
                    '--save-every=100', '--device-type=cuda',
                    '--run=' + os.environ.get('WANDB_RUN', 'native') + '-rl-smoke'], check=True)
    final = read(max((base / 'chatrl_checkpoints/rl-smoke').glob('meta_*.json'),
                     key=lambda p: int(p.stem.split('_')[-1])))
    validate_final(final, meta, dict(math_tokens=100000, code_tokens=100000))
    write(output, dict(status='executed', estimated_flops=estimate,
                      ledger=final['compute_ledger'], diagnostic_only=True,
                      limits='Tiny smoke tokenizer/weights never enter candidate ancestry; fixed native RL both domains, no quality claim.'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for name in ['admit', 'evaluate']:
        sub = commands.add_parser(name)
        sub.add_argument('--run-dir', required=True)
        sub.add_argument('--design', required=True)
    sub = commands.add_parser('smoke-rl')
    sub.add_argument('--out', required=True)
    args = parser.parse_args()
    if args.command == 'admit':
        admit(args.run_dir, args.design)
    elif args.command == 'evaluate':
        evaluate(args.run_dir, args.design)
    else:
        smoke_rl(args.out)


if __name__ == '__main__':
    main()
