"""Three matched-parent SFT follow-ups; native data, trainer and solver unchanged."""
import argparse
import copy
import hashlib
import json
import math
from pathlib import Path

from scripts.experiments import ROOT, digest, load_recipe, tree_hash, verify
from scripts.sft_coverage_study import LIMITS, MIXTURE, indexed_input, check as check_execution
from scripts.sft_scale_study import audit_packing, epoch_weight, TOK_HASH

SPEC = ROOT/'configs/studies/20261203-sft-followup-v1.json'
ARCHIVES = Path('/scratch/vagrawal/cs433-llm/archives')
CONTROL = '20261203-vagrawal-coverage768-01-sft-a01'
PARENT = '20261201-vagrawal-webmathcode-01-data-a02'
STEP_FLOPS = 405721225101312


def read(path): return json.loads(Path(path).read_text())


def write(path, value):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False); stream.write('\n')


def checked_json(archive, relative):
    archive = Path(archive); path = archive/relative
    expected = read(archive/'artifacts.json')[relative]
    if path.stat().st_size != expected['bytes'] or digest(path) != expected['sha256']:
        raise ValueError('Sealed artifact mismatch: '+str(path))
    return read(path)


def anchored_archive(run_id, archive_root=ARCHIVES):
    archive = Path(archive_root)/run_id
    locator = read(ROOT/'experiments/records'/run_id/'archive.json')
    if archive.as_uri() != locator['uri'] or digest(archive/'artifacts.json') != locator['artifact_index_sha256']:
        raise ValueError('Archive anchor mismatch: '+run_id)
    if checked_json(archive, 'run.json')['status'] != 'executed':
        raise ValueError('Producer did not execute: '+run_id)
    return archive


def assert_native_sources():
    reference = read(ROOT/'experiments/records'/CONTROL/'source_hashes.json')
    names = ['scripts/chat_sft.py','scripts/evaluate.py','solvers/default.py','nanochat/gpt.py',
             'nanochat/checkpoint_manager.py','nanochat/dataset.py','tasks/common.py',
             'tasks/registry.py','tasks/customjson.py','uv.lock']
    names += ['scripts/'+s+'.py' for s in ['prepare_data','tok_train','chat_rl']]
    names += ['nanochat/'+s+'.py' for s in ['compute','inference','engine','execution','datapipe','tokenizer','optim','rl']]
    names += ['nanochat/rl_exclude.json','tasks/eval_suite.py']
    names += ['tasks/'+s+'.py' for s in ['gsm8k','mbpp','tinygsm','metamath','magicoder','smoltalk']]
    names += [s for s in reference if s.startswith(('nanochat/','tasks/')) and s.endswith('.py')]
    names += [s for s in reference if s.startswith('data/val/')]
    if any(digest(ROOT/name) != reference[name] for name in names):
        raise ValueError('Native model/training/data/evaluation/lock differs from control')


def resolve_epochs(lengths, shares, pool_positions):
    """Native fractional epochs, with a hard bound on each physical row's copies."""
    if set(shares) != set(LIMITS) or set(lengths) != set(LIMITS):
        raise ValueError('Require all six full catalog sources')
    if not math.isfinite(pool_positions) or pool_positions <= 0 or not math.isclose(sum(shares.values()),1,abs_tol=1e-12):
        raise ValueError('Invalid finite pool or shares')
    weights = {}; nominal = {}
    for name, limit in LIMITS.items():
        if not math.isfinite(shares[name]) or shares[name] <= 0:
            raise ValueError('Every source needs a finite positive share')
        row_lengths = list(map(int, lengths[name]))
        if not row_lengths or any(n <= 0 or n > 1025 for n in row_lengths):
            raise ValueError('Invalid native retained row lengths')
        target = pool_positions*shares[name]
        if target > limit*sum(row_lengths):
            raise ValueError('Unique/bounded source capacity insufficient: '+name)
        weight, _ = epoch_weight(row_lengths, target)
        weight = float(f'{weight:.12f}')
        if weight <= 0 or weight > limit:
            raise ValueError('Epoch weight violates row-copy bound: '+name)
        full = int(weight); frac = weight-full
        count = max(1,int(frac*len(row_lengths))) if frac > 0 else 0
        actual = full*sum(row_lengths)+sum(row_lengths[:count])
        if actual + 1e-6 < target:
            raise ValueError('Serialized fractional epoch lost a required prefix row')
        weights[name] = weight; nominal[name] = actual
    return ','.join(f'{s}:{weights[s]:.12f}' for s in LIMITS), nominal


def validate_packing(report, target, steps, profiles):
    if report['totals']['compute_positions'] != steps*512*1024:
        raise ValueError('Packing horizon differs from policy command')
    for name, limit in LIMITS.items():
        c = report['coverage'][name]
        if c['unique_rows'] <= 0 or c['max_presentations'] > limit:
            raise ValueError('Missing source or row-copy policy violation: '+name)
        if limit == 1 and c['repeated_presentations']:
            raise ValueError('Larger source repeated: '+name)
        c['eligible_pool_rows'] = profiles[name]['counts']['documents']
        c['pool_coverage_fraction'] = c['unique_rows']/c['eligible_pool_rows']
        tolerance = max(.0005,.01*target[name])
        if abs(report['occupied_position_shares'][name]-target[name]) > tolerance:
            raise ValueError('Actual occupied share outside declared tolerance: '+name)


def prepare(output):
    import numpy as np
    from nanochat.common import get_base_dir
    from nanochat.tokenizer import get_tokenizer
    from scripts.audit_sft_coverage import require_full_catalog
    from scripts.sft_forensics import read_conversations
    assert_native_sources(); spec = read(SPEC); base = Path(get_base_dir())
    if tree_hash(base/'tokenizer') != TOK_HASH: raise ValueError('Fixed tokenizer mismatch')
    profiles = read(base/'audit/catalog_capacity.json')['sources']; tokenizer = get_tokenizer(); lengths = {}
    for name in LIMITS:
        manifest = read(base/'data/sft'/name/'manifest.json'); require_full_catalog(manifest)
        if manifest['fingerprint'] != profiles[name]['source_fingerprint'] or digest(base/'data/sft'/name/'train.jsonl') != profiles[name]['train_jsonl_sha256']:
            raise ValueError('Uncapped source/profile drift: '+name)
        values = []
        for row in read_conversations(base/'data/sft'/name/'train.jsonl'):
            if 'messages' not in row:
                row = {'messages':[{'role':'user','content':row['question']},{'role':'assistant','content':row['answer']}]}
            ids, _ = tokenizer.render_conversation(row,max_tokens=1026)
            values.append(min(len(ids),1025))
        if len(values) != manifest['counts']['train'] or sum(values) != profiles[name]['counts']['retained_tokens']:
            raise ValueError('Retained lengths differ from frozen full-catalog audit: '+name)
        lengths[name] = np.array(values,dtype=np.uint16)
        print('Length profile:',name,len(values),sum(values),flush=True)
    cache = base/'coverage/token_lengths.npz'; cache.parent.mkdir(parents=True,exist_ok=True)
    with cache.open('xb') as stream: np.savez_compressed(stream,**lengths)
    reference = read(base/'audit/coverage_allocation.json')['packing']['768']['totals']
    occupied_fraction = 1-reference['padding_positions']/reference['compute_positions']
    result = dict(designs={},tokenizer_sha256=TOK_HASH,presentation_limits=LIMITS,
                  input_fingerprints={s:profiles[s]['source_fingerprint'] for s in LIMITS},
                  row_length_cache_sha256=digest(cache),training_source_sha256=digest(ROOT/'scripts/chat_sft.py'),
                  observer_source_sha256=digest(ROOT/'scripts/sft_scale_study.py'))
    for kind in ['metacode768','tiny768']:
        design = spec['designs'][kind]; target = design['target_shares']; steps = design['steps']
        population = steps*512*1024*occupied_fraction*spec['candidate_pool_headroom']
        mixture, nominal = resolve_epochs(lengths,target,population)
        packing = audit_packing(mixture,tokenizer,horizons=(steps,),source_shares=target,coverage_limits=LIMITS)
        validate_packing(packing[str(steps)],target,steps,profiles)
        result['designs'][kind] = dict(mixture=mixture,steps=steps,target_shares=target,
                                      nominal_pool_positions=population,nominal_source_positions=nominal,packing=packing)
    result['limits'] = 'No policy updates. Exact native CPU packing replay excludes prefetch. Large-source rows at most once, GSM/MBPP at most twice; fractional views map to physical source rows. All source pools remain uncapped; prefixes set the finite native mixture, with5% headroom. Shares are occupied positions, not CLI epochs or exact independent source FLOPs. Zero-supervision microbatches fail admission.'
    write(output,result)


def admitted_design(kind, archive_root=ARCHIVES):
    spec = read(SPEC); design = spec['designs'][kind]
    if kind == 'long1109':
        archive = anchored_archive(design['proof_producer'],archive_root)
        proof = checked_json(archive,'metrics/coverage_allocation.json')
        original = checked_json(archive,'recipe.json')
        control = load_recipe(ROOT/'experiments/records'/CONTROL/'recipe.json')
        for destination in ['data/sft','tokenizer']:
            a = next(i for i in original['inputs'] if i['destination']==destination)
            b = next(i for i in control['inputs'] if i['destination']==destination)
            if a['sha256'] != b['sha256']: raise ValueError('Long proof uses different input pool')
        if proof['mixture'] != MIXTURE or proof['training_source_sha256'] != digest(ROOT/'scripts/chat_sft.py'):
            raise ValueError('Long native packing proof drift')
        if proof['tokenizer_sha256'] != TOK_HASH or '1109' not in proof['packing']:
            raise ValueError('Long proof lacks required horizon/tokenizer')
        return design,proof,archive
    archive = Path(archive_root)/spec['prep_id']; verify(archive)
    record = read(archive/'run.json')
    if record['id'] != spec['prep_id'] or record['status'] != 'executed' or record['recipe'] != load_recipe(ROOT/'configs/experiments/20261203-vagrawal-sftfollow-01-prep.json'):
        raise ValueError('Mixture preparation has not passed')
    for name,sha in read(archive/'source_hashes.json').items():
        if name.endswith('.py') or name=='uv.lock' or name.startswith('data/val/'):
            if digest(ROOT/name) != sha: raise ValueError('Preparation executable drift: '+name)
    proof = checked_json(archive,'metrics/mixture_allocation.json')
    if proof['tokenizer_sha256'] != TOK_HASH or proof['presentation_limits'] != LIMITS:
        raise ValueError('Mixture proof policy drift')
    selected = proof['designs'][kind]
    if selected['target_shares'] != design['target_shares'] or selected['steps'] != design['steps']:
        raise ValueError('Mixture design drift')
    return design,selected,archive


def build_recipe(kind, proof, proof_archive):
    """Pure command construction; caller pins and validates sealed proof inputs."""
    spec = read(SPEC); design = spec['designs'][kind]
    recipe = copy.deepcopy(load_recipe(ROOT/'experiments/records'/CONTROL/'recipe.json'))
    recipe.update(control=CONTROL,track='sft',hypothesis=design['hypothesis'],
       changes=['Three user-authorized independent SFT treatments; same archived base5176 weights/metadata/optimizer as the32.1548% control. No new pretraining, no prior SFT weights or SFT-stage resumption.',
                'Keep architecture/tokenizer/native trainer/packer/optimizer loading/all LR flags/batch512/micro32/context1024/oneGPU/bf16/SDPA/evaluation fixed. Only declared SFT horizon or finite source mixture changes.',
                'Uncapped full catalog pools, fixed source fingerprints and held-outs. Native fractional epochs resolve target shares for variants; all larger-source physical rows at most once and GSM/MBPP at most twice. Exact CPU packing/source-share/coverage admission required.',
                'Long1109 retains exact successful full-pool mixture and native schedule rule. Compare against coverage768 and against existing75%-parent1109. It restarts SFT from the shared pretrained parent; the earlier768 native LR had reached zero.',
                'Fresh official smoke gates all jobs. Reuse sealed identical1109 packing proof for the duration-only treatment; two new mixture proofs are produced at this source before their policy updates.'],
       selection_rule=f'Predeclared final SFT step{design["steps"]}; all638 official problems, original solver/defaults/oneGPU/batch256. Retain intermediate checkpoints and failures; scientific review pending.')
    recipe['inputs'] = [i for i in recipe['inputs'] if i['destination']!='audit/coverage_allocation.json']
    relative = 'metrics/coverage_allocation.json' if kind=='long1109' else 'metrics/mixture_allocation.json'
    recipe['inputs'].append(indexed_input(proof_archive,relative,'audit/'+Path(relative).name))
    stages = [dict(name='input-admission',module='scripts.sft_followup_study',distributed=False,
                   args=['admission','--kind='+kind,'--run-dir={run_dir}'])]
    for stage in recipe['stages']:
        if stage['name']=='execution-audit': continue
        if stage['name'] in ('budget','budget-detail'):stage['args']=['--plan='+design['plan']]
        if stage['name']=='sft':
            values={'num-iterations':str(design['steps']),'mixture':proof['mixture']}
            stage['args']=['--'+a[2:].split('=',1)[0]+'='+values.get(a[2:].split('=',1)[0],a.split('=',1)[1]) for a in stage['args']]
        stages.append(stage)
    stages.append(dict(name='execution-audit',module='scripts.sft_followup_study',distributed=False,
                       args=['check','--kind='+kind,'--run-dir={run_dir}']))
    recipe['stages']=stages
    return recipe


def recipe(kind,archive_root,output):
    assert_native_sources(); _,proof,archive=admitted_design(kind,archive_root)
    result=build_recipe(kind,proof,archive)
    write(output,result)


def local_proof(kind,base):
    if kind=='long1109':return read(base/'audit/coverage_allocation.json')
    return read(base/'audit/mixture_allocation.json')['designs'][kind]


def admission(kind,run_dir):
    assert_native_sources(); spec=read(SPEC); design=spec['designs'][kind];run=Path(run_dir);base=run/'base'
    proof=local_proof(kind,base); actual=read(run/'recipe.json')
    flags=next(s for s in actual['stages'] if s['name']=='sft')['args']
    expected=next(s for s in load_recipe(ROOT/'experiments/records'/CONTROL/'recipe.json')['stages'] if s['name']=='sft')['args']
    allowed={'num-iterations','mixture'}
    if [a for a in flags if a[2:].split('=')[0] not in allowed] != [a for a in expected if a[2:].split('=')[0] not in allowed]:
        raise ValueError('Undeclared native SFT argument change')
    options=dict(a[2:].split('=',1) for a in flags)
    if options['mixture'] != proof['mixture'] or int(options['num-iterations']) != design['steps']:
        raise ValueError('Command differs from packing proof')
    plan=read(ROOT/design['plan'])
    if [(s['stage'],s['steps'],s['batch_size']) for s in plan['train']] != [('pretraining',5176,512),('sft',design['steps'],512)]:
        raise ValueError('Plan differs from actual command/ancestor')
    reference_plan=read(ROOT/'configs/plans/20261201-sftscale-768.json')
    if plan['models'] != reference_plan['models'] or plan.get('data') != []:
        raise ValueError('Plan architecture/data-selection cost differs from control')
    control=load_recipe(ROOT/'experiments/records'/CONTROL/'recipe.json')
    if next(s for s in actual['stages'] if s['name']=='evaluate') != next(s for s in control['stages'] if s['name']=='evaluate'):
        raise ValueError('Official evaluation settings changed')
    stage=next(s for s in actual['stages'] if s['name']=='sft')
    if stage['module']!='scripts.chat_sft' or stage['distributed'] is not True:
        raise ValueError('Native training entry point changed')
    parents=lambda r:[i for i in r['inputs'] if i['destination'].startswith('base_checkpoints/')]
    if parents(actual) != parents(control):
        raise ValueError('Pretraining weights/metadata/optimizer input identity changed')
    parent=read(base/'base_checkpoints'/PARENT/'meta_005176.json')
    if parent['compute_ledger']['train_flops'] != 5176*STEP_FLOPS or parent['model_config'] != dict(sequence_len=1024,vocab_size=32768,n_layer=12,n_head=6,n_kv_head=6,n_embd=768,window_pattern='L'):
        raise ValueError('Parent compute/geometry differs')
    profiles=read(base/'audit/catalog_capacity.json')['sources']
    if kind!='long1109':
        bundle=read(base/'audit/mixture_allocation.json')
        if bundle['input_fingerprints'] != {s:profiles[s]['source_fingerprint'] for s in LIMITS}:
            raise ValueError('Mixture proof source identity differs')
        if bundle['tokenizer_sha256'] != TOK_HASH or bundle['training_source_sha256'] != digest(ROOT/'scripts/chat_sft.py') or bundle['observer_source_sha256'] != digest(ROOT/'scripts/sft_scale_study.py'):
            raise ValueError('Mixture proof tokenizer/native-loader/observer drift')
    target=proof['full_pool_nominal_shares'] if kind=='long1109' else design['target_shares']
    validate_packing(proof['packing'][str(design['steps'])],target,design['steps'],profiles)
    if tree_hash(base/'tokenizer') != TOK_HASH: raise ValueError('Tokenizer drift')
    for name in LIMITS:
        manifest=read(base/'data/sft'/name/'manifest.json')
        if manifest['fingerprint'] != profiles[name]['source_fingerprint']:
            raise ValueError('Source fingerprint differs from proof')
    smoke=ARCHIVES/spec['smoke_id'];verify(smoke)
    if read(smoke/'run.json')['status']!='executed':raise ValueError('Fresh smoke not passed')
    for name,sha in read(smoke/'source_hashes.json').items():
        if name.endswith('.py') or name=='uv.lock' or name.startswith('data/val/'):
            if digest(ROOT/name)!=sha:raise ValueError('Fresh smoke executable drift: '+name)
    write(run/'metrics/input_admission.json',dict(kind=kind,steps=design['steps'],parent=PARENT,parent_step=5176,
          expected_cumulative_flops=(5176+design['steps'])*STEP_FLOPS,source_shares=proof['packing'][str(design['steps'])]['occupied_position_shares'],
          coverage=proof['packing'][str(design['steps'])]['coverage'],fresh_smoke=spec['smoke_id'],source_and_command_checks='passed'))


def check(kind,run_dir):
    spec=read(SPEC);design=spec['designs'][kind];run=Path(run_dir);proof=local_proof(kind,run/'base')
    check_execution(kind,run,design=(design['steps'],PARENT,5176,CONTROL),mixture=proof['mixture'],proof=proof)


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('prepare');p.add_argument('--output',required=True)
    p=sub.add_parser('recipe');p.add_argument('--kind',choices=read(SPEC)['designs'],required=True);p.add_argument('--archive-root',default=str(ARCHIVES));p.add_argument('--output',required=True)
    for command in ['admission','check']:
        p=sub.add_parser(command);p.add_argument('--kind',choices=read(SPEC)['designs'],required=True);p.add_argument('--run-dir',required=True)
    args=parser.parse_args()
    if args.command=='prepare':prepare(args.output)
    elif args.command=='recipe':recipe(args.kind,args.archive_root,args.output)
    elif args.command=='admission':admission(args.kind,args.run_dir)
    else:check(args.kind,args.run_dir)


if __name__=='__main__':main()
