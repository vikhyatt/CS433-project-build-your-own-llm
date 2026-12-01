"""Pin the verified expanded FineWeb assets without retraining the fixed tokenizer."""
import argparse
import copy
import json
from pathlib import Path
from scripts.experiments import ROOT,digest,load_recipe,tree_hash,verify


def make_recipe(prepared, archive):
    prepared,archive=Path(prepared).resolve(),Path(archive).resolve()
    verify(prepared);verify(archive)
    if digest(prepared/'artifacts.json')!=digest(archive/'artifacts.json'):raise ValueError('Archive mismatch')
    rec=json.loads((prepared/'run.json').read_text())
    expected=load_recipe(ROOT/'configs/experiments/20261201-vagrawal-fineweb8-01-prep.json')
    if rec['status']!='executed' or rec['recipe']!=expected:raise ValueError('Expected completed exact expanded preparation recipe')
    hashes=json.loads((prepared/'source_hashes.json').read_text())
    for name in ('scripts/prepare_data.py','nanochat/datapipe.py','nanochat/tokenizer.py','scripts/tok_train.py','configs/data/20261201-fineweb8-v1.json'):
        if hashes[name]!=digest(ROOT/name):raise ValueError('Preparation source drift: '+name)
    data=prepared/'base/data'
    expanded=json.loads((data/'fineweb_expanded/manifest.json').read_text())
    if expanded['spec']!={'registry':'fineweb','num_shards':8} or len(expanded['inputs'])!=8:raise ValueError('Expected eight FineWeb shards')
    if expanded['counts']['train'] <= 4182360:raise ValueError('Expanded source did not add unique training documents')
    prior_web=json.loads((ROOT/'experiments/records/20261130-vagrawal-baseline-04-baseline-a01/base/data/fineweb/manifest.json').read_text())
    val_hashes=lambda manifest:[o['content_sha256'] for o in manifest['outputs'] if o['file'].startswith('val/')]
    if val_hashes(expanded)!=val_hashes(prior_web):raise ValueError('Pretraining held-out validation changed')
    base=load_recipe(ROOT/'configs/experiments/20261130-vagrawal-baseline-04-baseline.json')
    if tree_hash(prepared/'base/tokenizer')!=next(i['sha256'] for i in base['inputs'] if i['destination']=='tokenizer'):raise ValueError('Fixed tokenizer changed')
    for name in ('gsm8k','mbpp','tinygsm','smoltalk'):
        prior=ROOT/'experiments/records/20261130-vagrawal-baseline-04-baseline-a01/base/data/sft'/name/'manifest.json'
        if json.loads((data/'sft'/name/'manifest.json').read_text())['fingerprint']!=json.loads(prior.read_text())['fingerprint']:raise ValueError('SFT data changed')
    recipe=copy.deepcopy(load_recipe(ROOT/'configs/experiments/20261201-vagrawal-web2x-01.json'))
    recipe['hypothesis']='At fixed d12 and baseline SFT, doubling pretraining exposure while expanding FineWeb to eight shards and forbidding repeated source passes improves downstream validation. Corpus size and duration jointly differ from the baseline; not an iso-FLOP diversity ablation.'
    recipe['changes']=['Replaces user-cancelled fixed-corpus web2x-01; fresh random initialization, no cancelled checkpoint imported.','FineWeb source: four shards -> separate eight-shard fineweb_expanded alias, token share 100%; same standard pipeline and fixed tokenizer bytes. No new training text is generated.','2520 -> 5040 pretraining steps with the same normalized schedule rule; --max-source-epochs=1 stops before encoding any source epoch 2. This guard does not alter training batches if it never triggers. Baseline SFT and full official evaluation remain unchanged.','Temporary scratch bulk policy as explicitly authorized; compact evidence/logs in home/Git.']
    for stage in recipe['stages']:
        stage['args']=[a.replace('configs/plans/kuma_web_2x_v1.json','configs/plans/20261201-fineweb8-2x-v1.json').replace('--mixture=configs/mixtures/baseline.json','--mixture=configs/mixtures/20261201-fineweb8-v1.json') for a in stage['args']]
        if stage['name']=='pretrain':stage['args'].append('--max-source-epochs=1')
    recipe['inputs']=[dict(source=str(prepared/'base'/n),destination=n,sha256=tree_hash(prepared/'base'/n),producer_run=rec['id'],uri=archive.as_uri()) for n in ('data','tokenizer')]
    return recipe


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--prepared-run',required=True);p.add_argument('--archive',required=True);p.add_argument('--out',required=True);args=p.parse_args()
    recipe=make_recipe(args.prepared_run,args.archive)
    with Path(args.out).open('x') as f:json.dump(recipe,f,indent=2);f.write('\n')


if __name__=='__main__':main()
