"""Recorded F1 transfer/scale study; native training and evaluation remain unchanged."""
import argparse
import copy
import json
import math
from pathlib import Path
import subprocess
import sys

from scripts.experiments import ROOT, digest, load_recipe, tree_hash
from scripts.sft_followup_study import ARCHIVES, CONTROL, STEP_FLOPS, checked_json, assert_native_sources
from scripts.sft_coverage_study import LIMITS, MIXTURE, indexed_input
from scripts.sft_scale_study import TOK_HASH
from scripts.sft_selection_study import read, write

SPEC = ROOT/'configs/studies/20261212-f1-sft-rl-v1.json'
ROW_FLOPS = STEP_FLOPS//512


def spec():
    return read(SPEC)


def stage(name, command, **options):
    return dict(name=name,module='scripts.f1_study',distributed=False,
                args=[command]+['--'+k.replace('_','-')+'='+str(v) for k,v in options.items()])


def fresh_smoke():
    from scripts import mixture_sweep
    mixture_sweep.SPEC = SPEC
    mixture_sweep.fresh_smoke()


def producer(run_id):
    archive=ARCHIVES/run_id
    receipt=read(ARCHIVES.parent/'archive_receipts'/(run_id+'.json'))
    if not receipt['full_rsync_checksum_verified'] or receipt['artifact_index_sha256']!=digest(archive/'artifacts.json'):
        raise ValueError('Unverified producer destination: '+run_id)
    if checked_json(archive,'run.json')['status']!='executed':
        raise ValueError('Producer not executed: '+run_id)
    return archive


def identities(base):
    assert_native_sources()
    if tree_hash(base/'tokenizer')!=TOK_HASH:
        raise ValueError('Fixed tokenizer changed')
    reference=read(ROOT/'experiments/records'/CONTROL/'base/chatsft_checkpoints'/CONTROL/'meta_000768.json')
    expected=reference['compute_ledger']['stages'][-1]['data']['sft']
    actual={n:read(base/'data/sft'/n/'manifest.json')['fingerprint'] for n in LIMITS}
    if actual!=expected:
        raise ValueError('SFT fingerprints differ from control')


def allocate_scaled_rows(steps, code_rows, calc_capacity=None):
    total=steps*512;web=round(total*.2);remaining=total-web-code_rows
    calc=remaining//2
    if calc_capacity is not None:calc=min(calc,calc_capacity)
    weights=dict(fineweb=web,finemath_rest=remaining-calc,finemath_calc=calc,codeparrot=code_rows)
    if min(weights.values())<=0 or sum(weights.values())!=total:
        raise ValueError('Invalid finite source allocation')
    return weights


def validate_f1_parent(meta):
    st=meta['compute_ledger']['stages'];s=spec()
    reference=read(ROOT/'experiments/records'/CONTROL/'base/chatsft_checkpoints'/CONTROL/'meta_000768.json')
    if (len(st)!=1 or st[0]['init_from'] is not None
            or st[0]['step']!=5176 or meta['compute_ledger']['train_flops']!=5176*STEP_FLOPS
            or meta['model_config']!=reference['model_config']):
        raise ValueError('Wrong F1 pretrained parent or architecture')
    if s['f1_parent_mode']=='import' and st[0]['uid']!=s['f1_base_uid']:
        raise ValueError('Wrong imported parent UID')
    if s['f1_parent_mode']=='rebuild' and st[0].get('model_tag')!=s['f1_parent']:
        raise ValueError('Wrong rebuilt parent tag')


def packing(run_dir):
    from nanochat.tokenizer import get_tokenizer
    from scripts.sft_coverage_study import audit
    fresh_smoke();run=Path(run_dir);identities(run/'base')
    audit(run/'base/audit/catalog_capacity.json',run/'metrics/coverage_allocation.json',1109)
    report=read(run/'metrics/coverage_allocation.json')
    from scripts.sft_followup_study import validate_packing
    validate_packing(report['packing']['1109'],report['full_pool_nominal_shares'],1109,
                     read(run/'base/audit/catalog_capacity.json')['sources'])
    write(run/'metrics/packing_admission.json',dict(status='passed',steps=1109,
        tokenizer=TOK_HASH,training_sha256=digest(ROOT/'scripts/chat_sft.py'),
        observer_sha256=digest(ROOT/'scripts/sft_scale_study.py'),mixture=MIXTURE,
        source_fingerprints={n:read(run/'base/data/sft'/n/'manifest.json')['fingerprint'] for n in LIMITS}))


def capacity(run_dir):
    """Prove exact native crop capacity, refusing repeats before encoding next pass."""
    from nanochat.tokenizer import get_tokenizer
    from nanochat.dataloader import _source_batches
    from scripts.pretrain_data_study import rows_from_lengths
    fresh_smoke();run=Path(run_dir);base=run/'base';identities(base);s=spec()
    old=read(base/'audit/prior_code/allocation.json')
    if (old['tokenizer_sha256']!=TOK_HASH or old['loader_sha256']!=digest(ROOT/'nanochat/dataloader.py')
            or old['packed_loader_sha256']!=digest(ROOT/'nanochat/compute_mixture.py')
            or old['source_sha256']!=digest(ROOT/'scripts/codecap_study.py')):
        raise ValueError('Code quota proof implementation differs')
    if old['fingerprints']['codeparrot']!=read(base/'data/codeparrot/manifest.json')['fingerprint']:
        raise ValueError('Code quota source differs')
    if len(read(base/'data/codeparrot/manifest.json')['inputs'])!=10:
        raise ValueError('Require all ten catalog code files')
    code=old['code_capacity']['fixed_code_quota_rows'];steps=s['scaled_pretraining_steps']
    weights=allocate_scaled_rows(steps,code)
    expected=read(ROOT/'configs/data/20261212-f1-worked-calculations-v1.json')['pretrain']
    for name in weights:
        if read(base/'data'/name/'manifest.json')['spec']!=expected[name]:
            raise ValueError('Prepared source spec differs: '+name)
    tok=get_tokenizer();proofs={}
    for source in ('fineweb','finemath_rest','finemath_calc'):
        required=weights[source]+1024
        counts=dict(documents=0,encoded_tokens=0);complete=0
        class Exhausted(Exception):pass
        def lengths():
            for texts,state in _source_batches(source,'train',None,128):
                if state['epoch']!=1:raise Exhausted()
                encoded=tok.encode(texts,prepend=tok.get_bos_token_id(),num_threads=4)
                counts['documents']+=len(encoded);counts['encoded_tokens']+=sum(map(len,encoded))
                yield list(map(len,encoded))
        stream=rows_from_lengths(lengths())
        try:
            while complete<required:
                next(stream);complete+=1
                if complete%100000==0:print('Capacity:',source,complete,counts,flush=True)
        except Exhausted:
            if source!='finemath_calc':raise ValueError('Insufficient unique '+source+' capacity')
            # Predeclared coverage-first fallback: cap calc, transfer residual to rest.
            safe=((complete-1024)//512)*512
            if safe<=0:raise ValueError('No safe unique calculation capacity')
            weights=allocate_scaled_rows(steps,code,safe)
        proofs[source]=dict(verified_first_pass_rows=complete,reader_counts=counts)
    # A calc-cap fallback increases rest; rerun its final requirement rather than reuse a shorter proof.
    if proofs['finemath_rest']['verified_first_pass_rows']<weights['finemath_rest']+1024:
        source='finemath_rest';counts=dict(documents=0,encoded_tokens=0);complete=0
        stream=rows_from_lengths(lengths())
        try:
            while complete<weights[source]+1024:next(stream);complete+=1
        except Exhausted:raise ValueError('Residual unique math capacity insufficient')
        proofs[source]=dict(verified_first_pass_rows=complete,reader_counts=counts)
    if sum(weights.values())!=steps*512 or min(weights.values())<=0:
        raise ValueError('Invalid frozen row allocation')
    # Faithful F1 reproduction has a separately authorized three-pass code policy.
    source='codeparrot';counts={};complete=0
    required=math.ceil(5176*512*24/70)+1024
    def code_lengths():
        for texts,state in _source_batches(source,'train',None,128):
            epoch=state['epoch']
            if epoch>3:raise ValueError('F1 reproduction would exceed three code passes')
            encoded=tok.encode(texts,prepend=tok.get_bos_token_id(),num_threads=4)
            c=counts.setdefault(str(epoch),dict(documents=0,encoded_tokens=0))
            c['documents']+=len(encoded);c['encoded_tokens']+=sum(map(len,encoded))
            yield list(map(len,encoded))
    stream=rows_from_lengths(code_lengths())
    while complete<required:
        next(stream);complete+=1
        if complete%100000==0:print('F1 three-pass code capacity:',complete,counts,flush=True)
    proofs['rebuild_code']=dict(verified_rows=complete,reader_counts=counts,max_epochs=3)
    for name,units in (('fineweb',14),('finemath_rest',16),('finemath_calc',16)):
        if proofs[name]['verified_first_pass_rows']<math.ceil(5176*512*units/70)+1024:
            raise ValueError('Original F1 first-pass capacity insufficient: '+name)
    write(run/'metrics/allocation.json',dict(steps=steps,weights=weights,proofs=proofs,
        source_budget_percent={n:100*v*ROW_FLOPS/3e18 for n,v in weights.items()},
        fingerprints={n:read(base/'data'/n/'manifest.json')['fingerprint'] for n in weights},
        tokenizer=TOK_HASH,loader_sha256=digest(ROOT/'nanochat/dataloader.py'),
        packed_loader_sha256=digest(ROOT/'nanochat/compute_mixture.py'),
        observer_sha256=digest(Path(__file__)),code_capacity=old['code_capacity'],
        policy='Web/rest/calc first pass only. Code <=2 passes. Calc targets half math; if finite first-pass capacity is smaller, cap before repeat and transfer to rest. No outcome-based adjustment.'))


def sft_stage(parent,step):
    st=copy.deepcopy(read(ROOT/'configs/sft/control_coverage768_v1.json'))
    values={'model-tag':parent,'model-step':str(step),'num-iterations':'1109'}
    st['args']=['--'+a[2:].split('=',1)[0]+'='+values.get(a[2:].split('=',1)[0],a.split('=',1)[1]) for a in st['args']]
    return st


def plan(pt_steps,rl=False):
    p=copy.deepcopy(read(ROOT/'configs/plans/20261203-sftfollow-1109.json'))
    p['train'][0]['steps']=pt_steps
    if rl:p['train'].append(dict(model='policy',stage='rl',math_tokens=20000000,code_tokens=0))
    p['note']='F1 study: exact cumulative ancestors, native SFT1109 and optional fixed 20M math RL.'
    return p


def build_recipe(kind):
    s=spec();prep=producer(s['prep_id']);rl=kind.endswith('-rl')
    scaled=kind.startswith('scaled');rebuild=kind=='rebuild-pt';pt_steps=s['scaled_pretraining_steps'] if scaled else 5176
    rec=dict(version=1,owner='vagrawal',track='integration',control=s['controls'][kind],
        hypothesis=s['hypotheses'][kind],changes=s['changes'],
        selection_rule='Preselected final SFT1109 or native20M-token RL endpoint; full638/default solver, batch256/oneGPU. Independent review pending.',
        inputs=[],stages=[])
    if rl:
        parent=s['ids']['scaled' if scaled else 'transfer-sft'];archive=producer(parent)
        for f in ('model_001109.pt','meta_001109.json'):
            rec['inputs'].append(indexed_input(archive,'base/chatsft_checkpoints/'+parent+'/'+f))
        rec['inputs'].append(indexed_input(prep,'base/tokenizer'))
        problem=producer(s['rl_problem_producer'])
        rec['inputs'].append(indexed_input(problem,'base/data/rl/gsm8k'))
    else:
        for rel in ('base/data/sft','base/tokenizer','metrics/coverage_allocation.json','metrics/packing_admission.json'):
            rec['inputs'].append(indexed_input(prep,rel,None if rel.startswith('base/') else 'audit/'+Path(rel).name))
        if scaled or rebuild:
            parent='{run_id}'
            for name in ('fineweb','finemath_rest','finemath_calc','codeparrot'):
                rec['inputs'].append(indexed_input(prep,'base/data/'+name))
            rec['inputs'].append(indexed_input(prep,'metrics/allocation.json','audit/allocation.json'))
        else:
            parent=s['f1_parent']
            if s['f1_parent_mode']=='rebuild':
                archive=producer(parent)
                for f in ('model_005176.pt','meta_005176.json','optim_005176_rank0.pt'):
                    rec['inputs'].append(indexed_input(archive,'base/base_checkpoints/'+parent+'/'+f))
            else:rec['inputs'].extend(s['parent_inputs'])
    rec['stages']=[stage('input-admission','admit',kind=kind,run_dir='{run_dir}'),
        dict(name='budget',module='scripts.experiment_budget',distributed=False,args=['--plan='+s['plans'][kind]]),
        dict(name='flops',module='scripts.check_flops',distributed=False,args=['--depth=12','--aspect-ratio=64','--head-dim=128','--max-seq-len=1024','--window-pattern=L'])]
    if rl:
        rec['stages'] += [dict(name='rl',module='scripts.chat_rl',distributed=False,args=[
            '--source=sft','--model-tag='+parent,'--model-step=1109','--output-tag={run_id}',
            '--math-tokens=20000000','--code-tokens=0','--save-every=100','--run={run_id}-rl','--device-type=cuda']),
            stage('select-rl','select-rl',kind=kind,run_dir='{run_dir}'),
            stage('official-evaluation','evaluate-rl',kind=kind,run_dir='{run_dir}')]
    else:
        if scaled or rebuild:
            weights=dict(fineweb=14,finemath_rest=16,finemath_calc=16,codeparrot=24) if rebuild else checked_json(prep,'metrics/allocation.json')['weights']
            pt=copy.deepcopy(s['f1_pretraining_stage'] if rebuild else next(st for st in load_recipe(ROOT/'experiments/records/20261201-vagrawal-webmathcode-01-data-a02/recipe.json')['stages'] if st['name']=='pretrain'))
            values={'mixture':','.join(n+':'+str(v) for n,v in weights.items()),'num-iterations':str(pt_steps),
                    'max-source-epochs':'1' if rebuild else '2','repeat-sources':'codeparrot,finemath_calc' if rebuild else '',
                    'run':'{run_id}-pretrain'}
            pt['args']=['--'+a[2:].split('=',1)[0]+'='+values.get(a[2:].split('=',1)[0],a.split('=',1)[1]) for a in pt['args']]
            rec['stages'] += [pt,stage('source-allocation','source-check',kind=kind,run_dir='{run_dir}')]
        if not rebuild:
            rec['stages'] += [sft_stage(parent,pt_steps),dict(name='official-evaluation',module='scripts.capture_eval',distributed=False,args=['--model=sft:{run_id}:1109','--stem={run_dir}/metrics/final'])]
    rec['stages'].append(stage('execution-audit','check',kind=kind,run_dir='{run_dir}'))
    return rec


def admit(kind,run_dir):
    from scripts.plan_budget import cost
    fresh_smoke();s=spec();run=Path(run_dir);base=run/'base'
    if read(run/'recipe.json')!=build_recipe(kind):raise ValueError('Undeclared recipe or inputs')
    if tree_hash(base/'tokenizer')!=TOK_HASH:raise ValueError('Tokenizer drift')
    pt_steps=s['scaled_pretraining_steps'] if kind.startswith('scaled') else 5176
    expected=plan(pt_steps,kind.endswith('-rl'))
    if kind=='rebuild-pt':expected['train']=expected['train'][:1]
    if read(ROOT/s['plans'][kind])!=expected or cost(expected)['total']>=3e18:
        raise ValueError('Command/budget plan mismatch')
    if kind.endswith('-rl'):
        from nanochat import rl
        from nanochat.datapipe import read_manifest,exclude_signature
        parent=s['ids']['scaled' if kind.startswith('scaled') else 'transfer-sft']
        meta=read(base/'chatsft_checkpoints'/parent/'meta_001109.json')
        original=checked_json(producer(parent),'base/chatsft_checkpoints/'+parent+'/meta_001109.json')
        if meta!=original or meta['step']!=1109 or meta['compute_ledger']['train_flops']!=(pt_steps+1109)*STEP_FLOPS:
            raise ValueError('RL parent lineage mismatch')
        m=read_manifest('gsm8k','rl')
        if m['spec']!=rl.PROBLEM_SOURCES['gsm8k'] or m['decontamination']['exclude']!=exclude_signature(rl.excluded_problems('gsm8k')) or m['fingerprint']!=s['rl_fingerprint']:
            raise ValueError('Fixed RL data/exclusions changed')
    else:
        identities(base);p=read(base/'audit/packing_admission.json')
        if p['steps']!=1109 or p['training_sha256']!=digest(ROOT/'scripts/chat_sft.py') or p['observer_sha256']!=digest(ROOT/'scripts/sft_scale_study.py'):
            raise ValueError('Stale packing proof')
        if kind=='transfer-sft':
            validate_f1_parent(read(base/'base_checkpoints'/s['f1_parent']/'meta_005176.json'))
    write(run/'metrics/input_admission.json',dict(status='passed',kind=kind,planned_flops=cost(expected)['total'],fresh_smoke=s['smoke_id']))


def source_check(kind,run_dir):
    from scripts.check_source_allocation import audit_checkpoint
    run=Path(run_dir);p=read(run/'base/audit/allocation.json');rebuild=kind=='rebuild-pt';steps=5176 if rebuild else spec()['scaled_pretraining_steps']
    meta=read(run/'base/base_checkpoints'/run.name/f'meta_{steps:06d}.json')
    weights=dict(fineweb=14,finemath_rest=16,finemath_calc=16,codeparrot=24) if rebuild else p['weights']
    result=audit_checkpoint(meta,weights,steps,512,1024)
    epochs={n:v['epoch'] for n,v in meta['dataloader_state_dict']['sources'].items()}
    if any(epochs[n]!=1 for n in ('fineweb','finemath_rest','finemath_calc')) or epochs['codeparrot']>(3 if rebuild else 2):
        raise ValueError('Pretraining coverage policy failed')
    ledger=meta['compute_ledger'];st=ledger['stages']
    if len(st)!=1 or st[0]['init_from'] is not None or st[0]['data']['pretrain']!=p['fingerprints'] or ledger['train_flops']!=steps*STEP_FLOPS:
        raise ValueError('PT lineage/fingerprint/budget mismatch')
    if meta['user_config']['max_source_epochs']!=(1 if rebuild else 2) or meta['user_config']['repeat_sources']!=('codeparrot,finemath_calc' if rebuild else ''):
        raise ValueError('Native source guards differ')
    write(run/'metrics/source_allocation.json',dict(**result,reader_epochs=epochs))


def select_rl(kind,run_dir):
    from scripts.rl_study import validate_final
    run=Path(run_dir);s=spec();parent=s['ids']['scaled' if kind.startswith('scaled') else 'transfer-sft']
    directory=run/'base/chatrl_checkpoints'/run.name
    path=max(directory.glob('meta_*.json'),key=lambda p:int(p.stem.split('_')[-1]))
    meta=read(path);before=read(run/'base/chatsft_checkpoints'/parent/'meta_001109.json')
    validate_final(meta,before,dict(math_tokens=20000000,code_tokens=0))
    write(run/'metrics/selected_checkpoint.json',dict(step=meta['step'] if 'step' in meta else meta['compute_ledger']['stages'][-1]['step'],sha256=digest(path.with_name(path.name.replace('meta_','model_')).with_suffix('.pt')),compute_ledger=meta['compute_ledger']))


def evaluate_rl(kind,run_dir):
    run=Path(run_dir);step=read(run/'metrics/selected_checkpoint.json')['step']
    subprocess.run([sys.executable,'-m','scripts.capture_eval',f'--model=rl:{run.name}:{step}',f'--stem={run}/metrics/final'],check=True)


def check(kind,run_dir):
    run=Path(run_dir);s=spec();scaled=kind.startswith('scaled');pt_steps=s['scaled_pretraining_steps'] if scaled else 5176
    if kind=='rebuild-pt':
        validate_f1_parent(read(run/'base/base_checkpoints'/run.name/'meta_005176.json'))
        write(run/'metrics/final_protocol_audit.json',dict(status='executed',selected_step=5176,
            sha256=digest(run/'base/base_checkpoints'/run.name/'model_005176.pt'),review_status='awaiting independent review'))
        return
    result=read(run/'metrics/final.json')
    if sorted(v['n'] for v in result['summary']['subsets'].values())!=[91,147,200,200] or result['summary']['num_problems']!=638:
        raise ValueError('Incomplete official evaluation')
    if result['config']!=read(ROOT/'experiments/records'/CONTROL/'metrics/final.json')['config']:
        raise ValueError('Official inference configuration changed')
    if kind.endswith('-rl'):
        selected=read(run/'metrics/selected_checkpoint.json')
        if not math.isclose(selected['compute_ledger']['train_flops'],result['budget']['total_flops'],rel_tol=1e-12):raise ValueError('RL/evaluation ledger mismatch')
        write(run/'metrics/final_protocol_audit.json',dict(status='executed',selected=selected,review_status='awaiting independent review'))
    else:
        from scripts.sft_coverage_study import check as check_sft
        parent=run.name if scaled else s['f1_parent']
        check_sft('custom',run,design=(1109,parent,pt_steps,CONTROL),proof=read(run/'base/audit/coverage_allocation.json'))
        meta=read(run/'base/chatsft_checkpoints'/run.name/'meta_001109.json')
        expected=read(ROOT/'experiments/records'/CONTROL/'base/chatsft_checkpoints'/CONTROL/'meta_000768.json')['user_config'].copy()
        actual=meta['user_config'].copy();expected.update(model_step=pt_steps,num_iterations=1109)
        for key in ('model_tag','output_tag','run'):actual.pop(key,None);expected.pop(key,None)
        if actual!=expected:raise ValueError('Resolved SFT configuration differs')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['packing','capacity','recipe','admit','source-check','select-rl','evaluate-rl','check'])
    p.add_argument('--kind',choices=['rebuild-pt','transfer-sft','transfer-rl','scaled','scaled-rl']);p.add_argument('--run-dir');p.add_argument('--output');a=p.parse_args()
    if a.command=='recipe':write(a.output,build_recipe(a.kind))
    elif a.command=='packing':packing(a.run_dir)
    elif a.command=='capacity':capacity(a.run_dir)
    else:{'admit':admit,'source-check':source_check,'select-rl':select_rl,'evaluate-rl':evaluate_rl,'check':check}[a.command](a.kind,a.run_dir)


if __name__=='__main__':main()
