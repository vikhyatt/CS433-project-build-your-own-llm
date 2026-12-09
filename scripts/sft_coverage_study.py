"""Coverage-first SFT correction using the unchanged standard reader and trainer.

Large sources occur once in the mixture. Only GSM8K and MBPP may occur twice.
Native shuffled order and best-fit packing are retained and audited on CPU.
"""
import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
import re

from scripts.experiments import ROOT, digest, load_recipe, tree_hash, verify
from scripts.sft_scale_study import audit_packing, TOK_HASH

PREP = '20261203-vagrawal-coverage-01-prep-a01'
CONTROL = '20261201-vagrawal-sftscale-768-sft-a02'
PARENT = '20261201-vagrawal-webmathcode-01-data-a02'
SCALE_PARENT = '20261202-vagrawal-scale90-01-integration-a03'
LIMITS = {s + '_full': (2 if s in ('gsm8k', 'mbpp') else 1)
          for s in ('gsm8k', 'mbpp', 'tinygsm', 'metamathqa', 'magicoder', 'smoltalk')}
MIXTURE = ','.join(f'{s}:{n}' for s, n in LIMITS.items())
DESIGNS = {'balanced384': (384, PARENT, 5176, '20261201-vagrawal-sftscale-384-sft-a02'),
           'balanced768': (768, PARENT, 5176, CONTROL),
           'scale90': (1109, SCALE_PARENT, 5545, SCALE_PARENT)}
STEP_FLOPS = 405721225101312


def read(path): return json.loads(Path(path).read_text())


def write(path, value):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x') as f: json.dump(value, f, indent=2); f.write('\n')


def audit(profile, output, steps):
    from nanochat.common import get_base_dir
    from nanochat.tokenizer import get_tokenizer
    base = Path(get_base_dir()); p = read(profile)
    if tree_hash(base/'tokenizer') != TOK_HASH or p['tokenizer_sha256'] != TOK_HASH:
        raise ValueError('Fixed tokenizer mismatch')
    masses = {}
    for name, copies in LIMITS.items():
        m = read(base/'data/sft'/name/'manifest.json'); v = p['sources'][name]
        from scripts.audit_sft_coverage import require_full_catalog
        require_full_catalog(m)
        if v['source_fingerprint'] != m['fingerprint'] or v['train_jsonl_sha256'] != digest(base/'data/sft'/name/'train.jsonl'):
            raise ValueError('Profile/data drift: ' + name)
        masses[name] = v['counts']['retained_tokens'] * copies
    shares = {s: n/sum(masses.values()) for s, n in masses.items()}
    horizons = (384, 768) if steps == 768 else (steps,)
    packing = audit_packing(MIXTURE, get_tokenizer(), horizons=horizons,
                            source_shares=shares, coverage_limits=LIMITS)
    for report in packing.values():
        for name, c in report['coverage'].items():
            c['eligible_pool_rows'] = p['sources'][name]['counts']['documents']
            c['pool_coverage_fraction'] = c['unique_rows']/c['eligible_pool_rows']
    write(output, dict(mixture=MIXTURE, presentation_limits=LIMITS, packing=packing,
          full_pool_nominal_shares=shares, tokenizer_sha256=TOK_HASH,
          training_source_sha256=digest(ROOT/'scripts/chat_sft.py'),
          limits='Actual packed row identities exclude prefetch. Unique means distinct standard-pipeline source rows, not semantic deduplication across sources. Source proportions intentionally follow the uncapped one-pass pools, not the old repeated-source shares. Native shuffling may interleave the two allowed GSM/MBPP copies. No larger source may repeat. Stop rather than silently shorten training or add repeats.'))


def indexed_input(archive, relative, destination=None):
    archive = Path(archive); idx = read(archive/'artifacts.json')
    path = archive/relative
    if relative in idx:
        if destination is not None and Path(destination).name != path.name:
            raise ValueError('Single-file input must preserve basename for tree hash: '+relative+' -> '+destination)
        inv = {path.name: idx[relative]}
    else:
        prefix = relative + '/'
        inv = {k[len(prefix):]: v for k, v in idx.items() if k.startswith(prefix)}
    if not inv: raise ValueError('Missing sealed input: ' + relative)
    sha = hashlib.sha256(json.dumps(inv, sort_keys=True).encode()).hexdigest()
    return dict(source=str(path), destination=destination or relative.removeprefix('base/'),
                sha256=sha, producer_run=archive.name, uri=archive.as_uri())


def recipe(kind, archive, output):
    archive = Path(archive); verify(archive)
    r = read(archive/'run.json')
    if r['id'] != PREP or r['status'] != 'executed': raise ValueError('Preparation not executed')
    if r['recipe'] != load_recipe(ROOT/'configs/experiments/20261203-vagrawal-coverage-01-prep.json'):
        raise ValueError('Preparation recipe drift')
    for name, sha in read(archive/'source_hashes.json').items():
        if name.endswith('.py') or name == 'uv.lock' or name.startswith('data/val/'):
            if digest(ROOT/name) != sha: raise ValueError('Source drift: ' + name)
    steps, parent, pstep, control = DESIGNS[kind]
    proof = read(archive/'metrics/coverage_allocation.json')
    if proof['mixture'] != MIXTURE or '768' not in proof['packing']: raise ValueError('Missing native packing proof')
    rec = copy.deepcopy(load_recipe(ROOT/'experiments/records'/CONTROL/'recipe.json'))
    rec.update(track='sft' if kind != 'scale90' else 'integration', control=control,
        hypothesis='Coverage-first correction at matched parent and SFT compute: expand all eligible catalog rows before large-source repetition.',
        changes=['User2026-12-03 prioritizes unique coverage and accepts changed proportions. Six uncapped standard catalog pools; GSM/MBPP at most2 presentations per row, all four larger sources at most1. Native shuffle/packing/training/evaluation unchanged.',
                 'Same immutable pretraining model/optimizer and same final horizon as the paired old exposure run. Scale90 reuses its saved base5545; no extra pretraining and no old SFT policy weights.',
                 'Source proportions intentionally change with uncapped pool sizes; actual occupied/supervised shares and packed unique/repeated rows are recorded. This jointly changes quantity/mixture/repetition, not an isolated optimizer or duration contrast.',
                 'Mandatory fresh smoke, full-catalog profile, actual native CPU packing/novelty gate, budget and FLOP checks. Fail closed if finite unique pool cannot sustain the requested horizon.'],
        selection_rule=f'Predeclared final SFT step{steps}, all638 official problems, original solver/defaults/oneGPU/batch256. Retain failures and raw outputs; independent scientific review pending.', inputs=[])
    for rel, dest in [('base/data/sft', None), ('base/tokenizer', None),
                      ('metrics/catalog_capacity.json', 'audit/catalog_capacity.json'),
                      ('metrics/coverage_allocation.json', 'audit/coverage_allocation.json')]:
        rec['inputs'].append(indexed_input(archive, rel, dest))
    parent_archive = archive.parent/parent
    for suffix in ['model', 'meta', 'optim']:
        file = f'{suffix}_{pstep:06d}' + ('_rank0.pt' if suffix == 'optim' else '.json' if suffix == 'meta' else '.pt')
        rec['inputs'].append(indexed_input(parent_archive, f'base/base_checkpoints/{parent}/{file}'))
    plan = 'configs/plans/20261202-scale90-v1.json' if kind == 'scale90' else f'configs/plans/20261201-sftscale-{steps}.json'
    stages = []
    if steps == 1109:
        stages.append(dict(name='long-coverage-admission', module='scripts.sft_coverage_study', distributed=False,
            args=['audit', '--profile={base_dir}/audit/catalog_capacity.json', '--steps=1109', '--output={run_dir}/metrics/coverage_allocation.json']))
    for stage in rec['stages']:
        if stage['name'] == 'execution-audit': continue
        if stage['name'] in ('budget', 'budget-detail'): stage['args'] = ['--plan='+plan]
        if stage['name'] == 'sft':
            values = {'model-tag': parent, 'model-step': str(pstep), 'num-iterations': str(steps), 'mixture': MIXTURE}
            stage['args'] = ['--'+a[2:].split('=',1)[0]+'='+values.get(a[2:].split('=',1)[0], a.split('=',1)[1]) for a in stage['args']]
        stages.append(stage)
    stages.append(dict(name='execution-audit', module='scripts.sft_coverage_study', distributed=False,
                       args=['check', '--kind='+kind, '--run-dir={run_dir}']))
    rec['stages'] = stages
    write(output, rec)


def check(kind, run_dir, *, design=None, mixture=MIXTURE, proof=None, source_aliases=None):
    from nanochat.compute import ledger_from_meta
    run = Path(run_dir); steps, parent, pstep, _ = DESIGNS[kind] if design is None else design
    meta = read(run/'base/chatsft_checkpoints'/run.name/f'meta_{steps:06d}.json')
    prior = read(run/'base/base_checkpoints'/parent/f'meta_{pstep:06d}.json')
    before, after = ledger_from_meta(prior), ledger_from_meta(meta)
    expected = (pstep + steps)*STEP_FLOPS
    if not math.isclose(after['train_flops'],expected,rel_tol=1e-12) or before['train_flops'] != pstep*STEP_FLOPS:
        raise ValueError('Cumulative compute mismatch')
    if after['stages'][:-1] != before['stages'] or after['stages'][-1]['parent'] != f'base:{parent}:{pstep}':
        raise ValueError('Parent lineage mismatch')
    if meta['step'] != steps or meta['batch_size'] != 512 or meta['max_seq_len'] != 1024 or meta['device_batch_size'] != 32:
        raise ValueError('Actual horizon/batch/context mismatch')
    if meta['model_config'] != prior['model_config'] or meta['user_config']['mixture'] != mixture or meta['user_config']['load_optimizer'] != 1:
        raise ValueError('Model/mixture/optimizer policy drift')
    aliases = source_aliases or {}
    limits = {aliases.get(s,s):n for s,n in LIMITS.items()}
    fingerprints = {s:read(run/'base/data/sft'/s/'manifest.json')['fingerprint'] for s in limits}
    if after['stages'][-1]['data']['sft'] != fingerprints: raise ValueError('SFT ledger mismatch')
    if proof is None:
        proof = read(run/('metrics/coverage_allocation.json' if steps == 1109 else 'base/audit/coverage_allocation.json'))
    coverage = proof['packing'][str(steps)]['coverage']
    if set(coverage)!=set(limits) or any(c['max_presentations'] > limits[s] for s,c in coverage.items()): raise ValueError('Novelty policy failed')
    log = (run/'logs/sft.log').read_text(); losses = re.findall(r'step (\d+) .*?\| loss: ([^ ]+)',log)
    if [int(s) for s,_ in losses] != list(range(1,steps+1)) or any(not math.isfinite(float(v)) for _,v in losses):
        raise ValueError('Missing/nonfinite updates')
    for setting in ['Distributed world size: 1','COMPUTE_DTYPE: torch.bfloat16','using PyTorch SDPA fallback','Loaded optimizer state from pretrained checkpoint']:
        if setting not in log: raise ValueError('Missing runtime proof: '+setting)
    result = read(run/'metrics/final.json')
    if sorted(v['n'] for v in result['summary']['subsets'].values()) != [91,147,200,200] or not math.isclose(result['budget']['total_flops'],expected,rel_tol=1e-12):
        raise ValueError('Incomplete official result or incorrect budget')
    write(run/'metrics/final_protocol_audit.json',dict(steps=steps,parent=parent,parent_step=pstep,
          expected_cumulative_flops=expected,selected_checkpoint_sha256=digest(run/'base/chatsft_checkpoints'/run.name/f'model_{steps:06d}.pt'),
          coverage=coverage,review_status='awaiting independent scientific review',
          limits='Novelty measured by deterministic CPU replay of the exact unchanged loader/inputs; runtime steps/mixture/fingerprints checked. Not an independent GPU scientific review.'))


def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='command',required=True)
    a=sub.add_parser('audit');a.add_argument('--profile',required=True);a.add_argument('--steps',type=int,choices=(768,1109),required=True);a.add_argument('--output',required=True)
    a=sub.add_parser('recipe');a.add_argument('--kind',choices=DESIGNS,required=True);a.add_argument('--archive',required=True);a.add_argument('--output',required=True)
    a=sub.add_parser('check');a.add_argument('--kind',choices=DESIGNS,required=True);a.add_argument('--run-dir',required=True)
    args=p.parse_args()
    if args.command=='audit':audit(args.profile,args.output,args.steps)
    elif args.command=='recipe':recipe(args.kind,args.archive,args.output)
    else:check(args.kind,args.run_dir)


if __name__=='__main__':main()
