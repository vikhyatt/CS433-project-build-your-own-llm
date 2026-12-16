"""Frozen 95%-budget allocation study: capacity, native packing and lineage gates."""
import argparse
import ast
import copy
import hashlib
import math
from pathlib import Path
import re
import shutil
import tarfile

from scripts.experiments import ROOT, digest, load_recipe
from scripts import mixture_sweep as shared
from scripts.sft_followup_study import ARCHIVES, CONTROL, PARENT, STEP_FLOPS, checked_json
from scripts.sft_coverage_study import MIXTURE, LIMITS, indexed_input
from scripts.sft_selection_study import read, write

SPEC = ROOT/'configs/studies/20261209-budget95-v4.json'
ROW_FLOPS = STEP_FLOPS//512


def specification():
    return read(SPEC)


def configure():
    shared.SPEC = SPEC


def allocation(kind, code_rows):
    d = specification()['designs'][kind]
    total = d['pretraining_steps']*512
    web = (round(3e18*d['web_budget_percent']/100/ROW_FLOPS)
           if 'web_budget_percent' in d else round(total*.2))
    weights = dict(fineweb=web, finemath=total-web-code_rows, codeparrot=code_rows)
    if min(weights.values()) <= 0:
        raise ValueError('Nonpositive source allocation')
    return dict(source_weights=weights, source_positions={s:n*1024 for s,n in weights.items()},
                source_budget_percent={s:100*n*ROW_FLOPS/3e18 for s,n in weights.items()},
                pretraining_steps=d['pretraining_steps'], sft_steps=d['sft_steps'],
                cumulative_flops=(d['pretraining_steps']+d['sft_steps'])*STEP_FLOPS)


def proof_archive():
    configure()
    return shared.prepared()


def sealed_producer(run_id):
    archive = ARCHIVES/run_id
    receipt = read(ARCHIVES.parent/'archive_receipts'/(run_id+'.json'))
    if not receipt['full_rsync_checksum_verified'] or receipt['artifact_index_sha256'] != digest(archive/'artifacts.json'):
        raise ValueError('Unverified producer destination')
    if checked_json(archive, 'run.json')['status'] != 'executed':
        raise ValueError('Producer did not execute')
    return archive


def prepare_capacity(output):
    from nanochat.common import get_base_dir
    from nanochat.dataloader import _source_batches
    from nanochat.tokenizer import get_tokenizer
    from scripts.pretrain_data_study import rows_from_lengths
    configure(); shared.fresh_smoke()
    base = Path(get_base_dir()); shared.identities(base)
    old = read(base/'audit/prior_code/allocation.json')
    if old['tokenizer_sha256'] != shared.TOK_HASH or old['loader_sha256'] != digest(ROOT/'nanochat/dataloader.py') or old['packed_loader_sha256'] != digest(ROOT/'nanochat/compute_mixture.py'):
        raise ValueError('Code capacity implementation/tokenizer changed')
    if old['source_sha256'] != digest(ROOT/'scripts/codecap_study.py'):
        raise ValueError('Code capacity observer changed')
    fingerprints = {s:read(base/'data'/s/'manifest.json')['fingerprint'] for s in ('fineweb','finemath','codeparrot')}
    if fingerprints != old['fingerprints'] or len(read(base/'data/codeparrot/manifest.json')['inputs']) != 10:
        raise ValueError('Capacity source identities changed')
    code_rows = old['code_capacity']['fixed_code_quota_rows']
    if old['code_capacity']['reserved_headroom_rows'] < 1024:
        raise ValueError('Code capacity lacks buffer reserve')
    designs = {k:allocation(k, code_rows) for k in specification()['designs']}
    required = max(d['source_positions']['finemath'] for d in designs.values())
    tokenizer = get_tokenizer(); counts = dict(documents=0, encoded_tokens=0)

    def lengths():
        for texts, state in _source_batches('finemath','train',None,128):
            if state['epoch'] != 1:
                raise ValueError('Unique FineMath capacity insufficient; no mixture changes allowed')
            ids = tokenizer.encode(texts, prepend=tokenizer.get_bos_token_id(), num_threads=4)
            counts['documents'] += len(ids); counts['encoded_tokens'] += sum(map(len,ids))
            yield list(map(len,ids))

    stream = rows_from_lengths(lengths()); rows = 0
    while rows*1024 < required+1024*1024:
        next(stream); rows += 1
        if rows%200000 == 0:
            print('Unique math capacity rows:', rows, counts, flush=True)
    prior = read(ROOT/'experiments/records'/PARENT/'base/base_checkpoints'/PARENT/'meta_005176.json')
    required_web = max(d['source_positions']['fineweb'] for d in designs.values())
    if prior['dataloader_state_dict']['sources']['fineweb']['epoch'] != 1 or prior['source_tokens_consumed']['fineweb'] < required_web+1024*1024:
        raise ValueError('Missing unique FineWeb capacity')
    write(output, dict(designs=designs, code_capacity=old['code_capacity'], fingerprints=fingerprints,
        finemath=dict(verified_first_pass_positions=rows*1024, required_positions=required, reader_counts=counts),
        fineweb=dict(verified_first_pass_positions=prior['source_tokens_consumed']['fineweb'],required_positions=required_web),
        tokenizer_sha256=shared.TOK_HASH, source_sha256=digest(Path(__file__)),
        loader_sha256=digest(ROOT/'nanochat/dataloader.py'), packed_loader_sha256=digest(ROOT/'nanochat/compute_mixture.py')))


def validate_coverage(report, profiles, limits, unique_first, first_global):
    if set(report['coverage']) != set(limits) or not set(limits).issubset(profiles):
        raise ValueError('Coverage source identities differ from the active mixture')
    # The catalog profile also contains unused filtered aliases. They are not
    # members of this mixture and must never contribute to its denominator.
    expected = sum(profiles[name]['counts']['documents'] for name in limits)
    for name,c in report['coverage'].items():
        c['eligible_pool_rows'] = profiles[name]['counts']['documents']
        c['pool_coverage_fraction'] = c['unique_rows']/c['eligible_pool_rows']
        if c['max_presentations'] > limits[name]:
            raise ValueError('Row-copy limit exceeded')
        first = c['first_repeat']
        if unique_first and first and first['unique_rows_so_far'] < c['eligible_pool_rows']-100:
            raise ValueError('Premature source repetition beyond native packing-buffer allowance')
    if unique_first and first_global and first_global['unique_rows'] < expected-100:
        raise ValueError(f'Global unique-first order violated: observed={first_global["unique_rows"]}, active_pool={expected}, allowed_buffer=100')
    return expected


def recover_proofs(run_dir):
    """Reuse only passed immutable stages, with unchanged algorithms and inputs."""
    configure(); shared.fresh_smoke()
    run=Path(run_dir); base=run/'base'; recovered=base/'audit/recovered'
    original=read(recovered/'run.json'); hashes=read(recovered/'source_hashes.json')
    if original['id']!=specification()['recovery_producer'] or original['status']!='failed':
        raise ValueError('Unexpected recovery producer')
    current_inputs=read(run/'recipe.json')['inputs']
    if original['recipe']['inputs'] != [i for i in current_inputs if not i['destination'].startswith('audit/recovered/')]:
        raise ValueError('Cannot reuse proofs with different data/tokenizer/profile inputs')
    shared.identities(base)
    for name,sha in hashes.items():
        if name.startswith(('nanochat/','tasks/')) and name.endswith('.py') or name in ('scripts/chat_sft.py','scripts/sft_scale_study.py','scripts/budget95_sft.py','scripts/codecap_study.py','scripts/mixture_sweep.py','uv.lock'):
            if digest(ROOT/name)!=sha:
                raise ValueError('Changed numerical data/packing implementation: '+name)
    with tarfile.open(recovered/'source.tar') as source:
        old=source.extractfile('scripts/budget95_study.py').read()
    if hashlib.sha256(old).hexdigest()!=hashes['scripts/budget95_study.py']:
        raise ValueError('Recovered observer source bytes do not match producer')
    def function(text,name):
        return ast.dump(next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name==name),include_attributes=False)
    current=Path(__file__).read_text()
    for name in ('allocation','prepare_capacity'):
        if function(old,name)!=function(current,name):
            raise ValueError('Capacity/quota algorithm changed; fresh proof required')
    files={'allocation.json':'unique-pretraining-capacity',**{'packing-'+k+'.json':'packing-'+k for k in ('pt-heavy','balanced','repeat-native')}}
    passed={s['name'] for s in original['stages'] if s.get('exit_code')==0}
    if not set(files.values()).issubset(passed):
        raise ValueError('A requested reusable stage did not pass')
    allocation_proof=read(recovered/'allocation.json')
    if allocation_proof['source_sha256']!=hashes['scripts/budget95_study.py']:
        raise ValueError('Capacity observer provenance differs')
    if allocation_proof['designs']!={k:allocation(k,allocation_proof['code_capacity']['fixed_code_quota_rows']) for k in specification()['designs']}:
        raise ValueError('Scientific allocations changed')
    for kind in ('pt-heavy','balanced','repeat-native'):
        p=read(recovered/('packing-'+kind+'.json'));d=specification()['designs'][kind]
        if p['steps']!=d['sft_steps'] or p['order']!='native' or p['presentation_limits']!={s:n*d['copies'] for s,n in LIMITS.items()}:
            raise ValueError('Packing design changed')
        for key,path in [('training_source_sha256','scripts/chat_sft.py'),('wrapper_sha256','scripts/budget95_sft.py'),('observer_source_sha256','scripts/sft_scale_study.py')]:
            if p[key]!=digest(ROOT/path):raise ValueError('Packing source changed')
        validate_coverage(p['packing'],read(base/'audit/catalog_capacity.json')['sources'],p['presentation_limits'],False,p['first_global_repeat'])
    reused={}
    (run/'metrics').mkdir(parents=True,exist_ok=True)
    for name,stage_name in files.items():
        target=run/'metrics'/name
        if target.exists():raise FileExistsError(target)
        shutil.copy2(recovered/name,target)
        reused[name]=dict(sha256=digest(target),passed_producer_stage=stage_name)
    write(run/'metrics/proof_reuse.json',dict(producer=original['id'],producer_study_source_sha256=hashes['scripts/budget95_study.py'],
        current_study_source_sha256=digest(Path(__file__)),reused_files=reused,
        checks='Exact data/tokenizer/profile input descriptors, numerical reader/packer/render hashes, capacity/quota ASTs, scientific allocations, passed stage exits and recorder-verified imported bytes. Original proof bytes and source hashes preserved.'))


def packing(kind, output):
    from nanochat.common import get_base_dir
    from nanochat.tokenizer import get_tokenizer
    from scripts import sft_scale_study as observer
    from scripts.budget95_sft import ordering
    configure(); shared.fresh_smoke()
    if kind == 'shared-parent':
        report = read(Path(output).parent/'packing-repeat-native.json')
        report['kind'] = kind
        write(output,report)
        return
    base = Path(get_base_dir()); shared.identities(base)
    s = specification(); d = s['designs'][kind]
    reference = read(base/'audit/coverage_allocation.json')
    profile = read(base/'audit/catalog_capacity.json')['sources']
    limits = {name:limit*d['copies'] for name,limit in LIMITS.items()}
    mixture = ','.join(f'{name}:{limit}' for name,limit in limits.items())
    instances = []; receipts = []; original = observer.CoverageCounter

    class Counter(original):
        def __init__(self, limits):
            super().__init__(limits); self.global_first_repeat = None; instances.append(self)

        def observe(self, name, row, step):
            if self.rows[name][row] and self.global_first_repeat is None:
                self.global_first_repeat = dict(step=step, unique_rows=sum(map(len,self.rows.values())))
            super().observe(name,row,step)

    observer.CoverageCounter = Counter
    try:
        with ordering(d['order'], receipts.append):
            report = observer.audit_packing(mixture,get_tokenizer(),horizons=(d['sft_steps'],),
                source_shares=reference['full_pool_nominal_shares'],coverage_limits=limits)[str(d['sft_steps'])]
    finally:
        observer.CoverageCounter = original
    first_global = instances[0].global_first_repeat
    write(Path(output).with_suffix('.observed.json'),dict(kind=kind,packing=report,first_global_repeat=first_global,
        active_sources=list(limits),expected_active_pool_rows=sum(profile[n]['counts']['documents'] for n in limits)))
    validate_coverage(report,profile,limits,d['order']=='unique-first',first_global)
    if kind == 'pt-heavy' and report != reference['packing']['768']:
        raise ValueError('Control packing changed')
    write(output,dict(kind=kind,mixture=mixture,steps=d['sft_steps'],order=d['order'],
        presentation_limits=limits,packing=report,order_receipt=receipts[0],first_global_repeat=first_global,
        training_source_sha256=digest(ROOT/'scripts/chat_sft.py'),wrapper_sha256=digest(ROOT/'scripts/budget95_sft.py'),
        observer_source_sha256=digest(ROOT/'scripts/sft_scale_study.py'),tokenizer_sha256=shared.TOK_HASH))


def stage(name, command, kind):
    return dict(name=name,module='scripts.budget95_study',distributed=False,
                args=[command,'--kind='+kind,'--run-dir={run_dir}'])


def build_recipe(kind):
    configure(); s = specification(); d = s['designs'][kind]; archive = proof_archive()
    proof = checked_json(archive,'metrics/allocation.json'); selected = proof['designs'][kind]
    pack = checked_json(archive,'metrics/packing-'+kind+'.json')
    rec = copy.deepcopy(load_recipe(ROOT/'experiments/records'/CONTROL/'recipe.json'))
    rec.update(track='integration',control=d['control'],hypothesis=d['hypothesis'],
               changes=s['changes'],selection_rule=s['selection_rule'])
    rec['inputs'] = [i for i in rec['inputs'] if not i['destination'].startswith('base_checkpoints/')]
    for source in ('fineweb','finemath','codeparrot'):
        rec['inputs'].append(indexed_input(archive,'base/data/'+source))
    for file in ('allocation.json','packing-'+kind+'.json','proof_reuse.json'):
        rec['inputs'].append(indexed_input(archive,'metrics/'+file,'audit/'+file))
    pt = copy.deepcopy(next(st for st in load_recipe(ROOT/'experiments/records'/PARENT/'recipe.json')['stages'] if st['name']=='pretrain'))
    values = {'mixture':','.join(f'{n}:{v}' for n,v in selected['source_weights'].items()),
              'num-iterations':str(d['pretraining_steps']),'max-source-epochs':'2','repeat-sources':''}
    pt['args'] = ['--'+a[2:].split('=',1)[0]+'='+values.get(a[2:].split('=',1)[0],a.split('=',1)[1]) for a in pt['args']]
    own_parent = kind in ('pt-heavy','balanced','math85','shared-parent')
    parent_id = '{run_id}' if own_parent else s['shared_parent_id']
    if not own_parent:
        parent_archive = sealed_producer(s['shared_parent_id'])
        for suffix in ('model','meta','optim'):
            file = f'{suffix}_{d["pretraining_steps"]:06d}'+('_rank0.pt' if suffix=='optim' else '.json' if suffix=='meta' else '.pt')
            rec['inputs'].append(indexed_input(parent_archive,f'base/base_checkpoints/{s["shared_parent_id"]}/{file}'))
    stages = [stage('input-admission','admit',kind)]
    for st in rec['stages']:
        if st['name'] == 'execution-audit':
            continue
        if st['name'] in ('budget','budget-detail'):
            st['args'] = ['--plan='+d['plan']]
        if st['name'] == 'sft':
            if own_parent:
                stages.extend([pt,stage('source-allocation','source-check',kind)])
            else:
                stages.append(stage('source-allocation','source-check',kind))
            if kind == 'shared-parent':
                continue
            values = {'model-tag':parent_id,'model-step':str(d['pretraining_steps']),
                      'num-iterations':str(d['sft_steps']),'mixture':pack['mixture']}
            st['module'] = 'scripts.budget95_sft'
            st['args'] = ['--data-order='+d['order']]+['--'+a[2:].split('=',1)[0]+'='+values.get(a[2:].split('=',1)[0],a.split('=',1)[1]) for a in st['args']]
        if kind=='shared-parent' and st['name']=='evaluate':
            continue
        stages.append(st)
    if kind!='shared-parent':
        stages.append(stage('execution-audit','check',kind))
    rec['stages'] = stages
    return rec


def admission(kind,run_dir):
    configure(); shared.fresh_smoke()
    run = Path(run_dir); base = run/'base'; shared.identities(base)
    if read(run/'recipe.json') != build_recipe(kind):
        raise ValueError('Undeclared recipe/inputs')
    proof = read(base/'audit/allocation.json'); s = specification(); d = s['designs'][kind]
    reuse=read(base/'audit/proof_reuse.json')
    if (proof['source_sha256']!=reuse['producer_study_source_sha256'] or reuse['current_study_source_sha256']!=digest(Path(__file__))
            or digest(base/'audit/allocation.json')!=reuse['reused_files']['allocation.json']['sha256']
            or proof['designs'][kind] != allocation(kind,proof['code_capacity']['fixed_code_quota_rows'])):
        raise ValueError('Capacity arithmetic/source changed')
    plan = read(ROOT/d['plan']); reference = read(ROOT/'configs/plans/20261208-codecap70.json')
    reference['train'][0]['steps'] = d['pretraining_steps']
    if kind=='shared-parent':
        reference['train'] = reference['train'][:1]
    else:
        reference['train'][1]['steps'] = d['sft_steps']
    if {k:v for k,v in reference.items() if k!='note'} != {k:v for k,v in plan.items() if k!='note'}:
        raise ValueError('Command/compute-plan geometry mismatch')
    for source in ('fineweb','finemath'):
        if proof[source]['verified_first_pass_positions'] < proof['designs'][kind]['source_positions'][source]+1024*1024:
            raise ValueError('Unique pretraining source exhausted')
    pack = read(base/('audit/packing-'+kind+'.json'))
    if pack != checked_json(proof_archive(),'metrics/packing-'+kind+'.json') or pack['steps'] != d['sft_steps']:
        raise ValueError('Unsealed/mismatched packing proof')
    for key,path in [('training_source_sha256','scripts/chat_sft.py'),('wrapper_sha256','scripts/budget95_sft.py'),('observer_source_sha256','scripts/sft_scale_study.py')]:
        if pack[key] != digest(ROOT/path):
            raise ValueError('Packing executable changed')
    if kind!='shared-parent' and (d['pretraining_steps']+d['sft_steps']!=7024 or proof['designs'][kind]['cumulative_flops']>2.85e18):
        raise ValueError('Not a nominal 95% allocation')
    write(run/'metrics/input_admission.json',dict(status='passed',design=d,allocation=proof['designs'][kind],packing=pack))


def source_check(kind,run_dir):
    from scripts.check_source_allocation import audit_checkpoint
    run = Path(run_dir); s = specification(); d = s['designs'][kind]
    parent = run.name if kind in ('pt-heavy','balanced','math85','shared-parent') else s['shared_parent_id']
    meta = read(run/'base/base_checkpoints'/parent/f'meta_{d["pretraining_steps"]:06d}.json')
    proof = read(run/'base/audit/allocation.json')
    result = audit_checkpoint(meta,proof['designs'][kind]['source_weights'],d['pretraining_steps'],512,1024)
    epochs = {n:v['epoch'] for n,v in meta['dataloader_state_dict']['sources'].items()}
    if epochs != dict(fineweb=1,finemath=1,codeparrot=2):
        raise ValueError('Source-pass policy violated')
    ledger = meta['compute_ledger']; st = ledger['stages']
    if len(st)!=1 or st[0]['init_from'] is not None or st[0]['data']['pretrain']!=proof['fingerprints'] or ledger['train_flops']!=d['pretraining_steps']*STEP_FLOPS:
        raise ValueError('Pretraining origin/lineage/compute differs')
    if meta['user_config']['max_source_epochs']!=2 or meta['user_config']['repeat_sources']!='':
        raise ValueError('Missing native two-pass hard guard')
    write(run/'metrics/source_allocation.json',dict(**result,reader_epochs=epochs,parent=parent))


def check(kind,run_dir):
    import torch
    from nanochat.compute import ledger_from_meta
    run = Path(run_dir); base = run/'base'; s = specification(); d = s['designs'][kind]
    parent = run.name if kind in ('pt-heavy','balanced','math85') else s['shared_parent_id']
    prior = read(base/'base_checkpoints'/parent/f'meta_{d["pretraining_steps"]:06d}.json')
    meta = read(base/'chatsft_checkpoints'/run.name/f'meta_{d["sft_steps"]:06d}.json')
    ref = read(ROOT/'experiments/records'/CONTROL/'base/chatsft_checkpoints'/CONTROL/'meta_000768.json')
    pack = read(base/('audit/packing-'+kind+'.json'))
    actual = dict(meta['user_config']); expected = dict(ref['user_config'])
    expected.update(model_step=d['pretraining_steps'],num_iterations=d['sft_steps'],mixture=pack['mixture'])
    for name in ('model_tag','output_tag','run'):
        actual.pop(name,None); expected.pop(name,None)
    if actual!=expected or meta['model_config']!=prior['model_config'] or meta['model_config']!=ref['model_config']:
        raise ValueError('Undeclared resolved SFT/model changes')
    before,after = ledger_from_meta(prior),ledger_from_meta(meta)
    expected_cost = (d['pretraining_steps']+d['sft_steps'])*STEP_FLOPS
    if after['stages'][:-1]!=before['stages'] or after['stages'][-1]['parent']!=f'base:{parent}:{d["pretraining_steps"]}' or after['train_flops']!=expected_cost:
        raise ValueError('Ancestor ledger/cumulative budget mismatch')
    fingerprints = {name:read(base/'data/sft'/name/'manifest.json')['fingerprint'] for name in LIMITS}
    if after['stages'][-1]['data']['sft']!=fingerprints:
        raise ValueError('SFT fingerprints changed')
    if read(base/'audit/sft_order_runtime.json')!=pack['order_receipt']:
        raise ValueError('Training order differs from packing proof')
    log = (run/'logs/sft.log').read_text(); losses = re.findall(r'step (\d+) .*?\| loss: ([^ ]+)',log)
    if [int(n) for n,_ in losses]!=list(range(1,d['sft_steps']+1)) or any(not math.isfinite(float(v)) for _,v in losses):
        raise ValueError('Incomplete/nonfinite SFT updates')
    for setting in ('Distributed world size: 1','COMPUTE_DTYPE: torch.bfloat16','using PyTorch SDPA fallback','Loaded optimizer state from pretrained checkpoint'):
        if setting not in log:
            raise ValueError('Missing runtime proof: '+setting)
    groups = torch.load(base/'chatsft_checkpoints'/run.name/f'optim_{d["sft_steps"]:06d}_rank0.pt',map_location='cpu',weights_only=False)['param_groups']
    reference = read(ROOT/'experiments/records/20261205-vagrawal-half-lr-01-sft-a01/metrics/effective_lr_audit.json')['groups']
    if len(groups)!=len(reference) or any(not math.isclose(g['initial_lr'],r['control_initial_lr'],rel_tol=1e-12) for g,r in zip(groups,reference)):
        raise ValueError('SFT effective initial LR differs')
    result = read(run/'metrics/final.json')
    if sorted(v['n'] for v in result['summary']['subsets'].values())!=[91,147,200,200] or not math.isclose(result['budget']['total_flops'],expected_cost,rel_tol=1e-12):
        raise ValueError('Incomplete official evaluation or wrong cumulative budget')
    if result['budget']['data_flops']!=0 or result['budget']['rl_flops']!=0:
        raise ValueError('Unexpected selection/RL compute')
    write(run/'metrics/final_protocol_audit.json',dict(steps=d['sft_steps'],parent=parent,parent_step=d['pretraining_steps'],
        expected_cumulative_flops=expected_cost,coverage=pack['packing']['coverage'],first_global_repeat=pack['first_global_repeat'],
        selected_checkpoint_sha256=digest(base/'chatsft_checkpoints'/run.name/f'model_{d["sft_steps"]:06d}.pt'),
        review_status='awaiting independent scientific review',limits='Exact native CPU exposure replay, not direct per-row GPU telemetry. Scratch is temporary, not backup.'))


def order_smoke_args(run_id):
    # Native SFT checkpoints save val_bpb. Keep likelihood evaluation enabled
    # before the first intermediate save; --val-every controls a different score.
    return ['--data-order=unique-first','--source=base','--model-tag=smoke',
            '--model-step=100','--output-tag=order-smoke','--load-optimizer=1',
            '--mixture=gsm8k:4,mbpp:4','--max-seq-len=256',
            '--device-batch-size=8','--batch-size=16','--num-iterations=2',
            '--eval-every=1','--eval-tokens=16384','--val-every=-1','--save-every=1',
            '--run='+run_id+'-order-smoke']


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('command',choices=('preflight','smoke','smoke-order','recover','capacity','packing','recipe','admit','source-check','check'))
    p.add_argument('--kind',choices=specification()['designs']);p.add_argument('--output');p.add_argument('--run-dir')
    a = p.parse_args();configure()
    if a.command=='preflight':
        import unittest
        loader = unittest.TestLoader()
        tests = unittest.TestSuite([loader.discover(str(ROOT/'tests'),pattern=pattern)
            for pattern in ('test_experiments.py','test_budget95_study.py')])
        if not unittest.TextTestRunner(verbosity=2).run(tests).wasSuccessful():
            raise SystemExit('Recorder/import/recipe-matrix preflight failed')
    elif a.command=='smoke':shared.fresh_smoke()
    elif a.command=='recover':recover_proofs(a.run_dir)
    elif a.command=='smoke-order':
        import subprocess
        import sys
        # Like the provided kuma_smoke, this is a separate tiny diagnostic branch.
        # It never imports the smoke tokenizer/model into a candidate lineage.
        subprocess.run([sys.executable,'-m','scripts.budget95_sft']+
                       order_smoke_args(Path(a.run_dir).name),check=True)
    elif a.command=='capacity':prepare_capacity(a.output)
    elif a.command=='packing':packing(a.kind,a.output)
    elif a.command=='recipe':write(a.output,build_recipe(a.kind))
    elif a.command=='admit':admission(a.kind,a.run_dir)
    elif a.command=='source-check':source_check(a.kind,a.run_dir)
    else:check(a.kind,a.run_dir)


if __name__=='__main__':main()
