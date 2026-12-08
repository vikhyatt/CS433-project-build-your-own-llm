"""Two fixed-code-quota studies; native training, packing and evaluation unchanged."""
import argparse
import copy
import math
from pathlib import Path

from scripts.experiments import ROOT, digest, load_recipe
from scripts import mixture_sweep as shared
from scripts.sft_followup_study import ARCHIVES, CONTROL, PARENT, STEP_FLOPS, checked_json, validate_transfer_proof
from scripts.sft_coverage_study import indexed_input, check as check_sft
from scripts.sft_selection_study import read, write

SPEC = ROOT/'configs/studies/20261208-codecap-two-pass-v1.json'
ROW_FLOPS = STEP_FLOPS//512
HEADROOM_ROWS = 1024


def specification(): return read(SPEC)


def configure():
    # Process-local study configuration; original scripts/specs remain frozen.
    shared.SPEC=SPEC


def quotas(code_rows):
    """Same absolute web/code row quotas; only math absorbs additional steps."""
    web=round(3_000_000_000_000_000_000*14/(100*ROW_FLOPS))
    result={}
    for kind,d in specification()['designs'].items():
        rows=d['pretraining_steps']*512
        weights=dict(fineweb=web,finemath=rows-web-code_rows,codeparrot=code_rows)
        if any(v<=0 for v in weights.values()):raise ValueError('Invalid positive row quotas')
        result[kind]=dict(pretraining_steps=d['pretraining_steps'],source_weights=weights,
            source_positions={s:n*1024 for s,n in weights.items()},
            source_budget_percent={s:100*n*ROW_FLOPS/3e18 for s,n in weights.items()},
            cumulative_flops=(d['pretraining_steps']+768)*STEP_FLOPS)
    return result


class TwoPassBoundary(Exception): pass


def code_capacity(batches, tokenizer, train_rows):
    """Count completed native packed rows before any third-pass batch is encoded."""
    from scripts.pretrain_data_study import rows_from_lengths
    counters={};completed=0;first_repeat=None
    def lengths():
        nonlocal first_repeat
        for texts,state in batches:
            epoch=state['epoch']
            if epoch>2:raise TwoPassBoundary()
            if epoch==2 and first_repeat is None:first_repeat=completed
            ids=tokenizer.encode(texts,prepend=tokenizer.get_bos_token_id(),num_threads=4)
            c=counters.setdefault(str(epoch),dict(documents=0,encoded_tokens=0))
            c['documents']+=len(ids);c['encoded_tokens']+=sum(map(len,ids))
            yield [len(v) for v in ids]
    stream=rows_from_lengths(lengths())
    try:
        while True:
            next(stream);completed+=1
            if completed%100000==0:print('Code two-pass capacity rows:',completed,counters,flush=True)
    except TwoPassBoundary:pass
    if any(counters.get(str(e),{}).get('documents')!=train_rows for e in (1,2)):
        raise ValueError('Did not traverse full allowed catalog exactly twice')
    usable=((completed-HEADROOM_ROWS)//512)*512
    if usable<=0:raise ValueError('Insufficient two-pass capacity')
    return dict(completed_rows_before_third_refill=completed,fixed_code_quota_rows=usable,
        reserved_headroom_rows=completed-usable,source_epochs_encoded=counters,
        first_repeat_reader_output_row=first_repeat,maximum_allowed_code_epochs=2,
        limits='Third-pass batch is refused before tokenization. Incomplete final output row not counted. Two global batches plus rounding reserved for native document buffer/prefetch; near-two-pass exposure, not a claim of training every raw token. Reader traversal is distinct from actual packed row coverage.')


def prepare(output):
    from nanochat.common import get_base_dir
    from nanochat.dataloader import _source_batches
    from nanochat.tokenizer import get_tokenizer
    configure();shared.fresh_smoke();base=Path(get_base_dir());shared.identities(base);tok=get_tokenizer()
    manifest=read(base/'data/codeparrot/manifest.json')
    if len(manifest['inputs'])!=10:raise ValueError('Require full ten-file CodeParrot catalog')
    code=code_capacity(_source_batches('codeparrot','train',None,128),tok,manifest['counts']['train'])
    designs=quotas(code['fixed_code_quota_rows']);max_math=max(d['source_positions']['finemath'] for d in designs.values())
    math_counts=dict(documents=0,encoded_tokens=0);rows=0
    def lengths():
        for texts,state in _source_batches('finemath','train',None,128):
            if state['epoch']!=1:raise ValueError('FineMath needs repetition; stop, do not alter exposure')
            ids=tok.encode(texts,prepend=tok.get_bos_token_id(),num_threads=4)
            math_counts['documents']+=len(ids);math_counts['encoded_tokens']+=sum(map(len,ids))
            yield [len(x) for x in ids]
    from scripts.pretrain_data_study import rows_from_lengths
    stream=rows_from_lengths(lengths())
    while rows*1024<max_math+HEADROOM_ROWS*1024:
        next(stream);rows+=1
        if rows%250000==0:print('Unique FineMath capacity:',rows,flush=True)
    prior=read(ROOT/'experiments/records'/PARENT/'base/base_checkpoints'/PARENT/'meta_005176.json')
    required_web=max(d['source_positions']['fineweb'] for d in designs.values())
    if prior['dataloader_state_dict']['sources']['fineweb']['epoch']!=1 or prior['source_tokens_consumed']['fineweb']<required_web+HEADROOM_ROWS*1024:
        raise ValueError('No proven first-pass FineWeb capacity')
    write(output,dict(designs=designs,code_capacity=code,
        finemath=dict(verified_first_pass_positions=rows*1024,required_positions=max_math,reader_counts=math_counts),
        fineweb=dict(verified_first_pass_positions=prior['source_tokens_consumed']['fineweb'],required_positions=required_web),
        fingerprints={s:read(base/'data'/s/'manifest.json')['fingerprint'] for s in ('fineweb','finemath','codeparrot')},
        tokenizer_sha256=shared.TOK_HASH,source_sha256=digest(Path(__file__)),
        loader_sha256=digest(ROOT/'nanochat/dataloader.py'),packed_loader_sha256=digest(ROOT/'nanochat/compute_mixture.py')))


def build_recipe(kind):
    configure();s=specification();archive=shared.prepared();proof=checked_json(archive,'metrics/allocation.json');d=proof['designs'][kind]
    control=load_recipe(ROOT/'experiments/records'/CONTROL/'recipe.json');r=copy.deepcopy(control)
    r.update(control=s['designs'][kind]['control'],track='data',hypothesis=s['designs'][kind]['hypothesis'],changes=s['changes'],selection_rule=s['selection_rule'])
    r['inputs']=[i for i in r['inputs'] if not i['destination'].startswith('base_checkpoints/')]
    for source in ('fineweb','finemath','codeparrot'):r['inputs'].append(indexed_input(archive,'base/data/'+source))
    for name in ('allocation.json','control_packing.json'):r['inputs'].append(indexed_input(archive,'metrics/'+name,'audit/'+name))
    pt=copy.deepcopy(next(st for st in load_recipe(ROOT/'experiments/records'/PARENT/'recipe.json')['stages'] if st['name']=='pretrain'))
    mixture=','.join(f'{n}:{v}' for n,v in d['source_weights'].items())
    replacements={'mixture':mixture,'num-iterations':str(d['pretraining_steps']),'max-source-epochs':'2','repeat-sources':''}
    pt['args']=['--'+a[2:].split('=',1)[0]+'='+replacements.get(a[2:].split('=',1)[0],a.split('=',1)[1]) for a in pt['args']]
    stages=[dict(name='input-admission',module='scripts.codecap_study',distributed=False,args=['admit','--kind='+kind,'--run-dir={run_dir}'])]
    for st in r['stages']:
        if st['name']=='execution-audit':continue
        if st['name'] in ('budget','budget-detail'):st['args']=['--plan='+s['designs'][kind]['plan']]
        if st['name']=='sft':
            stages.extend([pt,dict(name='source-allocation',module='scripts.codecap_study',distributed=False,args=['source-check','--kind='+kind,'--run-dir={run_dir}'])])
            st['args']=['--model-tag={run_id}' if a.startswith('--model-tag=') else '--model-step='+str(d['pretraining_steps']) if a.startswith('--model-step=') else a for a in st['args']]
        stages.append(st)
    stages.append(dict(name='execution-audit',module='scripts.codecap_study',distributed=False,args=['check','--kind='+kind,'--run-dir={run_dir}']))
    r['stages']=stages;return r


def admission(kind,run_dir):
    configure();run=Path(run_dir);base=run/'base';shared.fresh_smoke();shared.identities(base)
    if read(run/'recipe.json')!=build_recipe(kind):raise ValueError('Undeclared commands/inputs')
    proof=read(base/'audit/allocation.json');archive=shared.prepared()
    if proof!=checked_json(archive,'metrics/allocation.json'):raise ValueError('Unsealed allocation proof')
    if proof['source_sha256']!=digest(Path(__file__)):raise ValueError('Allocation observer changed')
    d=proof['designs'][kind];steps=specification()['designs'][kind]['pretraining_steps']
    if proof['designs']!=quotas(proof['code_capacity']['fixed_code_quota_rows']):raise ValueError('Quota arithmetic changed')
    if sum(d['source_weights'].values())!=steps*512 or proof['code_capacity']['reserved_headroom_rows']<HEADROOM_ROWS:
        raise ValueError('Invalid horizon/code guard headroom')
    plan=read(ROOT/specification()['designs'][kind]['plan']);expected=read(ROOT/'configs/plans/20261201-sftscale-768.json')
    expected['train'][0]['steps']=steps
    if {k:v for k,v in plan.items() if k!='note'}!={k:v for k,v in expected.items() if k!='note'}:raise ValueError('Plan geometry/commands differ')
    packing=read(base/'audit/control_packing.json')
    if packing!=checked_json(archive,'metrics/control_packing.json'):raise ValueError('Packing proof differs')
    validate_transfer_proof(packing,read(base/'audit/coverage_allocation.json'),read(base/'audit/catalog_capacity.json')['sources'])
    if proof['finemath']['verified_first_pass_positions']<d['source_positions']['finemath']+HEADROOM_ROWS*1024:raise ValueError('Insufficient unique FineMath')
    if proof['fineweb']['verified_first_pass_positions']<d['source_positions']['fineweb']+HEADROOM_ROWS*1024:raise ValueError('Insufficient unique FineWeb')
    write(run/'metrics/input_admission.json',dict(status='passed',kind=kind,allocation=d,
        native_guard='max_source_epochs2, repeat_sources empty; first-pass web/math capacity separately proven; actual epochs audited before SFT',fresh_smoke=specification()['smoke_id']))


def source_check(kind,run_dir):
    from scripts.check_source_allocation import audit_checkpoint
    run=Path(run_dir);proof=read(run/'base/audit/allocation.json');d=proof['designs'][kind]
    m=read(run/'base/base_checkpoints'/run.name/f"meta_{d['pretraining_steps']:06}.json")
    result=audit_checkpoint(m,d['source_weights'],d['pretraining_steps'],512,1024)
    epochs={n:x['epoch'] for n,x in m['dataloader_state_dict']['sources'].items()}
    if epochs['fineweb']!=1 or epochs['finemath']!=1 or epochs['codeparrot']!=2:raise ValueError('Unexpected source repetition or code second pass not reached')
    if m['compute_ledger']['stages'][-1]['data']['pretrain']!=proof['fingerprints']:raise ValueError('PT data lineage changed')
    if m['user_config']['max_source_epochs']!=2 or m['user_config']['repeat_sources']!='':raise ValueError('Native two-pass guard missing')
    write(run/'metrics/source_allocation.json',dict(**result,reader_epochs=epochs,coverage_limits='Web/math first pass; code second pass with native hard stop before third-pass data.'))


def check(kind,run_dir):
    import torch
    run=Path(run_dir);s=specification();steps=s['designs'][kind]['pretraining_steps'];base=run/'base'
    meta=read(base/'chatsft_checkpoints'/run.name/'meta_000768.json')
    ref=read(ROOT/'experiments/records'/CONTROL/'base/chatsft_checkpoints'/CONTROL/'meta_000768.json')
    actual=dict(meta['user_config']);expected=dict(ref['user_config']);expected['model_step']=steps
    for key in ('run','model_tag','output_tag'):actual.pop(key,None);expected.pop(key,None)
    if actual!=expected:raise ValueError('SFT changed beyond parent step/identity')
    groups=torch.load(base/'chatsft_checkpoints'/run.name/'optim_000768_rank0.pt',map_location='cpu',weights_only=False)['param_groups']
    reference=read(ROOT/'experiments/records/20261205-vagrawal-half-lr-01-sft-a01/metrics/effective_lr_audit.json')['groups']
    if len(groups)!=len(reference) or any(not math.isclose(g['initial_lr'],r['control_initial_lr'],rel_tol=1e-12) for g,r in zip(groups,reference)):
        raise ValueError('SFT effective initial LRs changed')
    check_sft(kind,run,design=(768,run.name,steps,s['designs'][kind]['control']),proof=read(base/'audit/control_packing.json'))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['smoke','prepare','packing','recipe','admit','source-check','check'])
    p.add_argument('--kind',choices=['budget70','budget75']);p.add_argument('--output');p.add_argument('--run-dir');a=p.parse_args();configure()
    if a.command=='smoke':shared.fresh_smoke()
    elif a.command=='packing':shared.packing(a.output)
    elif a.command=='prepare':prepare(a.output)
    elif a.command=='recipe':write(a.output,build_recipe(a.kind))
    elif a.command=='admit':admission(a.kind,a.run_dir)
    elif a.command=='source-check':source_check(a.kind,a.run_dir)
    else:check(a.kind,a.run_dir)

if __name__=='__main__':main()
