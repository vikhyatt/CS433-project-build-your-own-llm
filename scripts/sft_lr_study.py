"""Strict admission and evidence checks for the single authorized half-LR SFT arm."""
import argparse
import copy
import json
import math
from pathlib import Path

from scripts.experiments import ROOT, digest, git, load_recipe, tree_hash, verify
from scripts.sft_followup_study import CONTROL, PARENT, STEP_FLOPS, ARCHIVES, assert_native_sources, anchored_archive, checked_json, validate_transfer_proof
from scripts.sft_coverage_study import MIXTURE, LIMITS, check as check_execution
from scripts.sft_scale_study import TOK_HASH, audit_packing

SPEC=ROOT/'configs/studies/20261205-sft-half-lr-calculator-v1.json'
def read(p):return json.loads(Path(p).read_text())
def write(p,d):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x') as f:json.dump(d,f,indent=2,allow_nan=False);f.write('\n')

def validate_scientific_diff(actual):
    control=load_recipe(ROOT/'experiments/records'/CONTROL/'recipe.json')
    get=lambda r,name:next(s for s in r['stages'] if s['name']==name)
    expected=copy.deepcopy(get(control,'sft'))
    expected['args']=[a.replace('--init-lr-frac=0.8','--init-lr-frac=0.4') for a in expected['args']]
    if get(actual,'sft')!=expected:raise ValueError('SFT must change only init_lr_frac 0.8 to0.4')
    if get(actual,'evaluate')!=get(control,'evaluate'):raise ValueError('Official evaluation drift')
    if actual['inputs'][:len(control['inputs'])]!=control['inputs']:raise ValueError('Original data/tokenizer/parent inputs changed')
    return control

def admission(run_dir):
    from scripts.audit_sft_coverage import require_full_catalog
    run=Path(run_dir);base=run/'base';spec=read(SPEC);assert_native_sources()
    control=validate_scientific_diff(read(run/'recipe.json'))
    if run.name!=spec['sft_attempt']:raise ValueError('Undeclared attempt ID')
    plan=read(ROOT/spec['plan']);reference=read(ROOT/'configs/plans/20261201-sftscale-768.json')
    if {k:v for k,v in plan.items() if k!='note'}!={k:v for k,v in reference.items() if k!='note'}:raise ValueError('Plan drift')
    smoke=ARCHIVES/spec['smoke_attempt'];verify(smoke)
    receipt=read(ARCHIVES.parent/'archive_receipts'/(spec['smoke_attempt']+'.json'))
    if receipt['artifact_index_sha256']!=digest(smoke/'artifacts.json') or not receipt['full_rsync_checksum_verified']:raise ValueError('Fresh smoke archive receipt differs')
    smoke_run=checked_json(smoke,'run.json')
    if smoke_run['commit']!=git('rev-parse','HEAD') or smoke_run['status']!='executed':raise ValueError('Fresh smoke failed or commit differs')
    if smoke_run['recipe']!=load_recipe(ROOT/'configs/experiments/20261205-vagrawal-half-lr-01-smoke.json'):raise ValueError('Fresh smoke recipe differs')
    for item in control['inputs']:
        producer=anchored_archive(item['producer_run'])
        if item['destination'].startswith('base_checkpoints/'):
            entry=read(producer/'artifacts.json')['base/'+item['destination']]
            if digest(base/item['destination'])!=entry['sha256']:raise ValueError('Parent bytes differ')
    if tree_hash(base/'tokenizer')!=TOK_HASH:raise ValueError('Tokenizer drift')
    profiles=read(base/'audit/catalog_capacity.json')['sources']
    for name in LIMITS:
        m=read(base/'data/sft'/name/'manifest.json');require_full_catalog(m)
        if m['fingerprint']!=profiles[name]['source_fingerprint'] or digest(base/'data/sft'/name/'train.jsonl')!=profiles[name]['train_jsonl_sha256']:raise ValueError('Source identity drift')
    write(run/'metrics/input_admission.json',dict(control=CONTROL,parent=PARENT,parent_step=5176,changed_argument={'init_lr_frac':[.8,.4]},fresh_smoke=spec['smoke_attempt'],cumulative_flops=5944*STEP_FLOPS,checks='Native sources and exact control commands/inputs/plan verified; fresh packing proof follows before updates.'))

def proof(run_dir):
    from nanochat.tokenizer import get_tokenizer
    run=Path(run_dir);base=run/'base'
    if not (run/'metrics/input_admission.json').exists():raise ValueError('Admission must precede packing')
    reference=read(base/'audit/coverage_allocation.json')
    packing=audit_packing(MIXTURE,get_tokenizer(),horizons=(768,),source_shares=reference['full_pool_nominal_shares'],coverage_limits=LIMITS)
    report=dict(mixture=MIXTURE,presentation_limits=LIMITS,packing=packing,full_pool_nominal_shares=reference['full_pool_nominal_shares'],tokenizer_sha256=TOK_HASH,training_source_sha256=digest(ROOT/'scripts/chat_sft.py'),observer_source_sha256=digest(ROOT/'scripts/sft_scale_study.py'))
    validate_transfer_proof(report,reference,read(base/'audit/catalog_capacity.json')['sources'])
    write(run/'metrics/coverage_allocation.json',report)

def selected(run_dir):
    run=Path(run_dir);folder=run/'base/chatsft_checkpoints'/run.name
    steps=[int(p.stem.split('_')[-1]) for p in folder.glob('meta_*.json')]
    if not steps or max(steps)!=768:raise ValueError('Predeclared final768 absent or later step present')
    meta=read(folder/'meta_000768.json');control=read(ROOT/'experiments/records'/CONTROL/'base/chatsft_checkpoints'/CONTROL/'meta_000768.json')
    left=copy.deepcopy(control['user_config']);right=copy.deepcopy(meta['user_config'])
    for k in ['run','output_tag']:left.pop(k,None);right.pop(k,None)
    left['init_lr_frac']=.4
    if right!=left:raise ValueError('Actual user config differs beyond half LR')
    if meta['model_config']!=control['model_config']:raise ValueError('Architecture drift')
    write(run/'metrics/selected_checkpoint.json',dict(step=768,sha256=digest(folder/'model_000768.pt'),selection_rule='Predeclared final768; no retrospective best checkpoint selection.',compute_ledger=meta['compute_ledger']))

def compare_groups(ref,actual):
    if len(ref)!=len(actual):raise ValueError('Optimizer groups differ')
    groups=[]
    for i,(a,b) in enumerate(zip(ref,actual)):
        keys=lambda g:{k:v for k,v in g.items() if k not in ['lr','initial_lr','params']}
        if keys(a)!=keys(b) or a['params']!=b['params']:raise ValueError('Optimizer metadata drift')
        if a['initial_lr']<=0 or not math.isclose(b['initial_lr'],a['initial_lr']/2,rel_tol=1e-12):raise ValueError('Effective initial LR not halved')
        groups.append(dict(group=i,kind=b['kind'],control_initial_lr=a['initial_lr'],actual_initial_lr=b['initial_lr'],final_lr=b['lr']))
    return groups

def check(run_dir):
    import torch
    run=Path(run_dir);base=run/'base';proof_=read(run/'metrics/coverage_allocation.json')
    validate_transfer_proof(proof_,read(base/'audit/coverage_allocation.json'),read(base/'audit/catalog_capacity.json')['sources'])
    ref=torch.load(base/'references/control/optim_000768_rank0.pt',map_location='cpu',weights_only=False)['param_groups']
    actual=torch.load(base/'chatsft_checkpoints'/run.name/'optim_000768_rank0.pt',map_location='cpu',weights_only=False)['param_groups']
    groups=compare_groups(ref,actual)
    write(run/'metrics/effective_lr_audit.json',dict(groups=groups,optimizer_policy='Same pretraining optimizer import and native SFT optimizer metadata; only initial learning-rate scale halved.'))
    check_execution('half_lr',run,design=(768,PARENT,5176,CONTROL),proof=proof_)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['admit','proof','selected','check']);p.add_argument('--run-dir',required=True);a=p.parse_args()
    {'admit':admission,'proof':proof,'selected':selected,'check':check}[a.command](a.run_dir)

if __name__=='__main__':main()
