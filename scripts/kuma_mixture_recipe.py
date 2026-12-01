"""Generate hash-pinned parallel mixture recipes from a verified shared preparation."""
import argparse
import copy
import json
from pathlib import Path
from scripts.experiments import ROOT,digest,load_recipe,tree_hash,verify


def make_recipe(prepared,archive,allocation_path):
    prepared,archive=Path(prepared).resolve(),Path(archive).resolve()
    verify(prepared);verify(archive)
    if digest(prepared/'artifacts.json')!=digest(archive/'artifacts.json'):raise ValueError('Archive differs from preparation')
    record=json.loads((prepared/'run.json').read_text())
    if record['status']!='executed' or record['recipe']!=load_recipe(ROOT/'configs/experiments/20261201-vagrawal-mixprep-01.json'):raise ValueError('Unexpected preparation')
    hashes=json.loads((prepared/'source_hashes.json').read_text())
    for name in ('scripts/prepare_data.py','nanochat/datapipe.py','nanochat/tokenizer.py','scripts/tok_train.py','configs/data/20261201-math-code-v1.json'):
        if hashes[name]!=digest(ROOT/name):raise ValueError('Preparation source/config drift: '+name)
    data=prepared/'base/data';base=load_recipe(ROOT/'configs/experiments/20261130-vagrawal-baseline-04-baseline.json')
    if tree_hash(prepared/'base/tokenizer')!=next(i['sha256'] for i in base['inputs'] if i['destination']=='tokenizer'):raise ValueError('Fixed tokenizer changed')
    prior=ROOT/'experiments/records/20261130-vagrawal-baseline-04-baseline-a01/base/data'
    for name in ('fineweb','sft/gsm8k','sft/mbpp','sft/tinygsm','sft/smoltalk'):
        if json.loads((data/name/'manifest.json').read_text())['fingerprint']!=json.loads((prior/name/'manifest.json').read_text())['fingerprint']:raise ValueError('Baseline data changed: '+name)
    for name,shards in (('finemath',32),('codeparrot',10)):
        manifest=json.loads((data/name/'manifest.json').read_text())
        if manifest['spec']!={'registry':name,'num_shards':shards} or len(manifest['inputs'])!=shards:raise ValueError('Domain data specification mismatch')
    allocation=json.loads(Path(allocation_path).read_text())
    if allocation['control']!='20261130-vagrawal-baseline-04-baseline-a01':raise ValueError('Unexpected measured control')
    plan=json.loads((ROOT/allocation['plan']).read_text())
    mixture=json.loads((ROOT/allocation['mixture']).read_text())
    if plan['train'][0]['steps']!=allocation['pretraining_steps'] or allocation['batch_size']!=512 or allocation['sequence_len']!=1024 or mixture['sources']!=allocation['source_weights']:
        raise ValueError('Allocation, compute plan and actual training commands disagree')
    from scripts.plan_budget import cost
    import math
    if not math.isclose(cost(plan)['total'],allocation['total_flops'],rel_tol=1e-12):
        raise ValueError('Analytical compute plan differs from declared allocation')
    recipe=copy.deepcopy(base)
    recipe.update(track='data',control=allocation['control'],hypothesis=allocation['hypothesis'],changes=[
        'User-authorized interleaved pretraining compute allocation, not dataset percentages. Allocation plan: '+str(allocation_path),
        'Source-homogeneous BOS/best-fit/cropped rows realize source compute shares within one row. Completed-update counters exclude prefetch and are stored in checkpoint ledger and W&B.',
        'FineWeb uses the original four-shard baseline source; FineMath-4+ uses 32 shards; CodeParrot uses all ten catalog shards when present. FineWeb/FineMath first-pass guarded; CodeParrot can repeat only after catalog exhaustion.',
        'Fresh random initialization. Same architecture, optimizer settings, normalized LR schedule rule, fixed tokenizer, baseline SFT and official full evaluation. SFT source step follows the declared pretraining horizon.',
        'Temporary scratch bulk archives, home/Git compact evidence. Separate source checkout per concurrently running experiment; shared pinned environment is reused without dependency installation.'])
    steps=allocation['pretraining_steps']
    for stage in recipe['stages']:
        stage['args']=[a.replace('configs/plans/team_baseline_v1.json',allocation['plan']).replace('--mixture=configs/mixtures/baseline.json','--mixture='+allocation['mixture']).replace('--num-iterations=2520',f'--num-iterations={steps}').replace('--model-step=2520',f'--model-step={steps}') for a in stage['args']]
        if stage['name']=='pretrain':
            stage['args']+=['--mixture-unit=packed','--max-source-epochs=1']
            if allocation['allow_repeat_after_catalog_exhaustion']:stage['args'].append('--repeat-sources='+','.join(allocation['allow_repeat_after_catalog_exhaustion']))
    pos=next(i for i,s in enumerate(recipe['stages']) if s['name']=='sft')
    recipe['stages'].insert(pos,dict(name='source-allocation',module='scripts.check_source_allocation',distributed=False,args=['--run-dir={run_dir}','--allocation='+str(allocation_path),'--output={run_dir}/metrics/source_allocation.json']))
    recipe['inputs']=[dict(source=str(prepared/'base'/n),destination=n,sha256=tree_hash(prepared/'base'/n),producer_run=record['id'],uri=archive.as_uri()) for n in ('data','tokenizer')]
    return recipe


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--prepared-run',required=True);p.add_argument('--archive',required=True);p.add_argument('--allocation',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    recipe=make_recipe(a.prepared_run,a.archive,a.allocation)
    with Path(a.out).open('x') as f:json.dump(recipe,f,indent=2);f.write('\n')


if __name__=='__main__':main()
