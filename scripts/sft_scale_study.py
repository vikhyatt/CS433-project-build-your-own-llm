"""Resolve and audit the authorized six-source SFT scaling study; training stays unmodified."""
import argparse
import ast
import bisect
from collections import Counter, defaultdict
import copy
import json
import math
from pathlib import Path
from types import SimpleNamespace

from scripts.experiments import ROOT, digest, load_recipe, tree_hash, verify
from scripts.sft_forensics import read_conversations

# User revision: chat20%; preserve all five task sources' relative proportions.
_TASK_FACTOR = .8 / .9025
SOURCES = {s: v * _TASK_FACTOR for s, v in
           {'gsm8k': .05, 'mbpp': .0025, 'tinygsm_scale': .25,
            'metamathqa': .35, 'magicoder': .25}.items()}
SOURCES['smoltalk'] = .2
HORIZONS = (384, 768)
PARENT = '20261201-vagrawal-webmathcode-01-data-a02'
PREP = '20261201-vagrawal-sftscale-02-prep-a01'
TOK_HASH = 'a0ad5a347ebb10977544a8249fa345f9814c0048dc2f6a708f8d7eed60c696db'


def epoch_weight(lengths, target):
    """Represent a token-sized source allocation using standard full epochs + prefix."""
    total = sum(lengths)
    if not total or not lengths: raise ValueError('Empty source')
    full = int(target // total)
    cumulative = [0]
    for n in lengths: cumulative.append(cumulative[-1] + n)
    prefix = bisect.bisect_left(cumulative, target - full * total)
    if prefix == len(lengths): full += 1; prefix = 0
    weight = full + ((prefix + .25) / len(lengths) if prefix else 0)
    if weight <= 0: raise ValueError('Every source must be present')
    return weight, full * total + cumulative[prefix]


def pipeline_row_identity(task, index):
    """Map native full/fractional Task views to their physical catalog row."""
    while True:
        index = task.start + int(index) * task.step
        if hasattr(task, 'filepath'):
            return Path(task.filepath).parent.name, int(index)
        if not hasattr(task, 'task'):
            raise ValueError('Coverage observer requires a standard pipeline task/view')
        task = task.task


def audit_packing(mixture, tokenizer, horizons=HORIZONS, source_shares=None, coverage_limits=None,
                  share_tolerance=.025, on_microbatch=None):
    """Observe the original CPU generator; __iter__ records only actually packed docs.

    share_tolerance=None skips only the fixed-target share comparison (for candidates without a
    predefined allocation); every other check is unchanged. on_microbatch(step, identities) is
    called once per consumed (never prefetched) microbatch with its (source, row) sequence."""
    import torch
    desired = SOURCES if source_shares is None else source_shares
    from tasks.registry import build_sft_mixture
    train, val, _ = build_sft_mixture(mixture)
    current = [None]; current_row = [None]; packed = []
    coverage = CoverageCounter(coverage_limits) if coverage_limits is not None else None
    original_get = train.get_example
    def get(index):
        position = int(train.order[index]); j = bisect.bisect_right(train.starts, position) - 1
        task = train.tasks[j]
        current[0], current_row[0] = pipeline_row_identity(task, position - int(train.starts[j]))
        return original_get(index)
    train.get_example = get
    class ObservedTokens(list):
        def __init__(self, ids, source, mask, row):
            super().__init__(ids); self.source = source; self.targets = sum(mask); self.row = row
        def __iter__(self):
            packed.append((self.source, len(self), self.targets, self.row))
            return super().__iter__()
    class Observer:
        def get_bos_token_id(self): return tokenizer.get_bos_token_id()
        def render_conversation(self, conversation, max_tokens):
            ids, mask = tokenizer.render_conversation(conversation, max_tokens=max_tokens)
            return ObservedTokens(ids, current[0], mask, current_row[0]), mask
    source = ROOT / 'scripts/chat_sft.py'
    node = next(n for n in ast.parse(source.read_text()).body
                if isinstance(n, ast.FunctionDef) and n.name == 'sft_data_generator_bos_bestfit')
    ns = dict(torch=torch, args=SimpleNamespace(max_seq_len=1024, device_batch_size=32,
              num_iterations=max(horizons)), train_dataset=train, val_dataset=val,
              ddp_rank=0, ddp_world_size=1, grad_accum_steps=16, device=torch.device('cpu'),
              device_type='cpu', tokenizer=Observer(), last_step=False,
              approx_progress=0., current_epoch=1)
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(source), 'exec'), ns)
    loader = ns['sft_data_generator_bos_bestfit']('train')
    totals = Counter(); per_source = defaultdict(Counter); reports = {}
    def fetch():
        packed.clear(); xy = next(loader)
        lengths = loader.gi_frame.f_locals['row_lengths']; i = 0; counts = defaultdict(Counter); identities = []
        for length in lengths:
            position = 0
            while position < length:
                name, n, labels, row = packed[i]; i += 1
                identities.append((name, row))
                counts[name]['conversations'] += 1
                counts[name]['target_positions'] += n - (position == 0)
                counts[name]['supervised_positions'] += labels
                position += n
            if position != length: raise ValueError('Observer row alignment failure')
        if i != len(packed): raise ValueError('Observer conversation alignment failure')
        return xy, counts, sum(1025 - n for n in lengths), identities
    (x, y), counts, padding, identities = fetch()
    for step in range(1, max(horizons) + 1):
        if ns['last_step']: raise ValueError('Mixture exhausted before requested horizon')
        for micro in range(16):
            if not bool((y != -1).any()):
                raise ValueError('Packing admission found a zero-supervision microbatch')
            if coverage is not None:
                for name, row in identities: coverage.observe(name, row, step)
            if on_microbatch is not None:
                on_microbatch(step, identities)
            totals['compute_positions'] += y.numel()
            totals['supervised_positions'] += int((y != -1).sum())
            totals['padding_positions'] += padding
            for name, c in counts.items(): per_source[name].update(c)
            if sum(c['supervised_positions'] for c in counts.values()) != int((y != -1).sum()):
                raise ValueError('Observer loss-mask count mismatch')
            (x, y), counts, padding, identities = fetch()  # next prefetched batch is not counted
        if step in horizons:
            if totals['compute_positions'] != step * 512 * 1024: raise ValueError('Step budget mismatch')
            if sum(c['target_positions'] for c in per_source.values()) + totals['padding_positions'] != totals['compute_positions']:
                raise ValueError('Source/padding accounting mismatch')
            if any(per_source[s]['conversations'] <= 0 for s in desired):
                raise ValueError('A required source is absent')
            occupied = totals['compute_positions'] - totals['padding_positions']
            shares = {s: per_source[s]['target_positions']/occupied for s in desired}
            if share_tolerance is not None and any(abs(shares[s] - desired[s]) > share_tolerance for s in desired):
                raise ValueError('Realized source allocation deviates by >2.5 percentage points')
            reports[str(step)] = dict(totals=copy.deepcopy(dict(totals)),
                per_source={s:dict(c) for s,c in per_source.items()}, occupied_position_shares=shares)
            if coverage is not None:
                reports[str(step)]['coverage'] = coverage.summary()
            print('Packing audit:', step, shares, flush=True)
    return reports


class CoverageCounter:
    """Count consumed pipeline-row identities, independently of reader prefetch."""
    def __init__(self, limits):
        if not limits or any(type(v) is not int or v < 1 for v in limits.values()):
            raise ValueError('Require explicit positive integer per-row presentation limits')
        self.limits = limits
        self.rows = {name: Counter() for name in limits}
        self.first = {}

    def observe(self, name, row, step):
        counts = self.rows[name]
        counts[row] += 1
        if counts[row] > self.limits[name]:
            raise ValueError(f'Coverage policy violation: {name} row {row} exceeds {self.limits[name]} presentations')
        if counts[row] == 2 and name not in self.first:
            self.first[name] = dict(step=step, unique_rows_so_far=len(counts))

    def summary(self):
        return {name: dict(unique_rows=len(rows), presentations=sum(rows.values()),
                          repeated_presentations=sum(v - 1 for v in rows.values()),
                          max_presentations=max(rows.values(), default=0),
                          first_repeat=self.first.get(name), limit=self.limits[name])
                for name, rows in self.rows.items()}


def resolve(output, source_shares=None):
    from nanochat.common import get_base_dir
    from nanochat.tokenizer import get_tokenizer
    base = Path(get_base_dir()); tokenizer = get_tokenizer()
    if tree_hash(base/'tokenizer') != TOK_HASH: raise ValueError('Fixed tokenizer mismatch')
    desired = SOURCES if source_shares is None else source_shares
    if set(desired) != set(SOURCES) or any(v <= 0 for v in desired.values()) or not math.isclose(sum(desired.values()), 1):
        raise ValueError('Require all six sources with positive shares summing to one')
    stats={}; weights={}; nominal={}
    # One common shuffled pool has 20% headroom beyond the longer run. Both jobs
    # consume the same deterministic stream, differing only in horizon/LR progress.
    pool_positions=max(HORIZONS)*512*1024*1.2
    for name,share in desired.items():
        lengths=[]; c=Counter(); manifest=json.loads((base/'data/sft'/name/'manifest.json').read_text())
        for doc in read_conversations(base/'data/sft'/name/'train.jsonl'):
            if 'messages' not in doc: doc={'messages':[{'role':'user','content':doc['question']},{'role':'assistant','content':doc['answer']}]}
            ids,mask=tokenizer.render_conversation(doc,max_tokens=10**9)
            lengths.append(min(len(ids),1025)); c['unique_documents']+=1
            c['truncated_documents']+=len(ids)>1025; c['full_targets']+=sum(mask[1:])
            c['retained_targets']+=sum(mask[1:1025]);c['zero_retained_targets']+=not any(mask[1:1025])
        weights[name],nominal[name]=epoch_weight(lengths,pool_positions*share)
        stats[name]={**dict(c),'fingerprint':manifest['fingerprint'],'retained_tokens':sum(lengths)}
        print('Profile:',name,stats[name],flush=True)
    mixture=','.join(f'{s}:{w:.12f}' for s,w in weights.items())
    report=dict(mixture=mixture,desired_occupied_position_shares=desired,nominal_tokens=nominal,
                source_profiles=stats,packing=audit_packing(mixture,tokenizer,source_shares=desired),
                tokenizer_sha256=TOK_HASH,training_source_sha256=digest(ROOT/'scripts/chat_sft.py'),
                limitations='CPU replay of unchanged generator, not a quality measurement. Source compute attribution uses occupied target positions with padding separate; attention spans packed conversations. Runtime checkpoint steps/ledger must also be verified.')
    out=Path(output);out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('x') as f:json.dump(report,f,indent=2);f.write('\n')


def make_recipe(prepared,archive,steps,out):
    prepared,archive=Path(prepared),Path(archive);verify(prepared);verify(archive)
    rec=json.loads((prepared/'run.json').read_text())
    if rec['id']!=PREP or rec['status']!='executed' or digest(prepared/'artifacts.json')!=digest(archive/'artifacts.json'):
        raise ValueError('Preparation is not successfully archived')
    if rec['recipe']!=load_recipe(ROOT/'configs/experiments/20261201-vagrawal-sftscale-02-prep.json'):
        raise ValueError('Unexpected preparation recipe')
    source_hashes=json.loads((prepared/'source_hashes.json').read_text())
    # Generated recipe commits may differ; all executable/protected inputs must match.
    for name,h in source_hashes.items():
        if name.endswith('.py') or name=='uv.lock' or name.startswith('data/val/'):
            if digest(ROOT/name)!=h: raise ValueError('Executable/input drift: '+name)
    allocation=json.loads((prepared/'metrics/sft_allocation.json').read_text())
    if steps not in HORIZONS or str(steps) not in allocation['packing']:raise ValueError('Unaudited horizon')
    template=load_recipe(ROOT/f'configs/experiments/20261201-vagrawal-sftscale-{steps}-v2-template.json')
    template['inputs']=[dict(source=str(archive/'base'/n),destination=n,
        sha256=tree_hash(archive/'base'/n),producer_run=PREP,uri=archive.as_uri())
        for n in ['data/sft','tokenizer']]
    template['inputs']+=json.loads((ROOT/'configs/sft/20261201-parent-inputs.json').read_text())
    for stage in template['stages']:
        if stage['module']=='scripts.chat_sft':
            stage['args']=[a.replace('--mixture=RESOLVED', '--mixture='+allocation['mixture']) for a in stage['args']]
    with Path(out).open('x') as f:json.dump(template,f,indent=2);f.write('\n')


def check_run(run_dir,steps):
    run=Path(run_dir);meta_path=run/'base/chatsft_checkpoints'/run.name/f'meta_{steps:06d}.json'
    meta=json.loads(meta_path.read_text());parent=json.loads((run/'base/base_checkpoints'/PARENT/'meta_005176.json').read_text())
    from nanochat.compute import ledger_from_meta
    actual=ledger_from_meta(meta);prior=ledger_from_meta(parent)
    expected=prior['train_flops']+steps*512*1024*773851824
    if meta['step']!=steps or not math.isclose(actual['train_flops'],expected,rel_tol=1e-12):raise ValueError('Actual SFT steps or lineage compute differs')
    result=json.loads((run/'metrics/final.json').read_text())
    if sum(s['n'] for s in result['summary']['subsets'].values())!=638:raise ValueError('Incomplete official evaluation')
    report=dict(steps=steps,parent_step=5176,expected_cumulative_flops=expected,
                selected_model_sha256=digest(meta_path.with_name(f'model_{steps:06d}.pt')),
                status='mechanical checks passed; independent scientific review pending')
    (run/'metrics/sft_execution_audit.json').write_text(json.dumps(report,indent=2)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    q=sub.add_parser('resolve');q.add_argument('--output',required=True);q.add_argument('--shares',help='JSON object of six occupied-position share targets; default retains original study')
    q=sub.add_parser('recipe');q.add_argument('--prepared',required=True);q.add_argument('--archive',required=True);q.add_argument('--steps',type=int,required=True);q.add_argument('--out',required=True)
    q=sub.add_parser('check');q.add_argument('--run-dir',required=True);q.add_argument('--steps',type=int,required=True)
    a=p.parse_args()
    if a.command=='resolve':resolve(a.output, json.loads(Path(a.shares).read_text()) if a.shares else None)
    elif a.command=='recipe':make_recipe(a.prepared,a.archive,a.steps,a.out)
    else:check_run(a.run_dir,a.steps)

if __name__=='__main__':main()
