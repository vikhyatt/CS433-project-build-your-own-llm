"""Audit completed SFT scaling scores/lineage and quantify fixed-checkpoint uncertainty."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import random
import re

from scripts.analyze_experiment import audit
from scripts.experiments import ROOT,digest
from scripts.report_mixture_results import PROTECTED

CONTROL='20261201-vagrawal-webmathcode-01-data-a02'
PREP='20261201-vagrawal-sftscale-02-prep-a01'


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--inputs',required=True);p.add_argument('--control-inputs',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    out=Path(a.out);out.mkdir(parents=True,exist_ok=False)
    suite=[json.loads(l) for f in sorted((ROOT/'data/val').glob('*.jsonl')) for l in f.read_text().splitlines() if l.strip()]
    parent=ROOT/'experiments/records'/CONTROL;ph=json.loads((parent/'source_hashes.json').read_text());pr=json.loads((parent/'recipe.json').read_text())
    oldmeta=json.loads((parent/'base/chatsft_checkpoints'/CONTROL/'meta_000085.json').read_text())
    oldpre=json.loads((parent/'base/base_checkpoints'/CONTROL/'meta_005176.json').read_text())
    prep=ROOT/'experiments/records'/PREP;allocation=json.loads((prep/'metrics/sft_allocation.json').read_text())
    reports={};rows={};checks={}
    for label,steps in [('control',85),('384',384),('768',768)]:
        rid=CONTROL if label=='control' else f'20261201-vagrawal-sftscale-{steps}-sft-a02'
        record=ROOT/'experiments/records'/rid;inputs=Path(a.control_inputs) if label=='control' else Path(a.inputs)/rid
        run=json.loads((record/'run.json').read_text());idx=json.loads((record/'artifacts.json').read_text());hashes=json.loads((record/'source_hashes.json').read_text());recipe=json.loads((record/'recipe.json').read_text())
        assert run['status']=='executed' and run['nproc']==1 and all(s['exit_code']==0 for s in run['stages'])
        for name in (*PROTECTED,'nanochat/gpt.py','scripts/chat_sft.py','uv.lock'):assert hashes[name]==ph[name],name
        for f in (ROOT/'data/val').glob('*.jsonl'):assert hashes[f.relative_to(ROOT).as_posix()]==digest(f)
        for name,entry in idx.items():
            if (record/name).is_file():assert digest(record/name)==entry['sha256'],name
        for name in ['logs/sft.log','metrics/final_outputs.jsonl']:assert digest(inputs/name)==idx[name]['sha256'],name
        result=json.loads((record/'metrics/final.json').read_text());data=[json.loads(l) for l in (inputs/'metrics/final_outputs.jsonl').read_text().splitlines()]
        counts,wins,_=audit(result,data,suite);rows[label]={r['id']:r for r in data}
        assert result['config']==json.loads((parent/'metrics/final.json').read_text())['config']
        assert next(s['args'] for s in recipe['stages'] if s['name']=='evaluate')==next(s['args'] for s in pr['stages'] if s['name']=='evaluate')
        meta=json.loads((record/'base/chatsft_checkpoints'/rid/f'meta_{steps:06d}.json').read_text())
        ledger=meta['compute_ledger'];assert meta['step']==steps and meta['model_config']==oldmeta['model_config'] and meta['batch_size']==512 and meta['max_seq_len']==1024 and meta['device_batch_size']==32
        assert ledger['stages'][0]==oldpre['compute_ledger']['stages'][0] and len(ledger['stages'])==2
        assert math.isclose(ledger['stages'][-1]['flops'],steps*405721225101312,rel_tol=1e-12)
        assert ledger['train_flops']==result['budget']['total_flops'] and result['budget']['within_budget'] and ledger['train_flops']<3e18
        log=(inputs/'logs/sft.log').read_text();step_losses=re.findall(r'step (\d+) .*?loss: ([\d.]+)',log)
        assert [int(s) for s,v in step_losses]==list(range(1,steps+1)) and all(math.isfinite(float(v)) for s,v in step_losses)
        assert 'Loaded optimizer state from pretrained checkpoint' in log and 'torch.bfloat16' in log and 'SDPA fallback' in log
        if label!='control':
            assert ledger['stages'][-1]['parent']==f'base:{CONTROL}:5176'
            assert ledger['stages'][-1]['mixture']==allocation['mixture']
            assert ledger['stages'][-1]['tokens']==allocation['packing'][label]['totals']['compute_positions']
            for name,fp in ledger['stages'][-1]['data']['sft'].items():assert json.loads((record/'base/data/sft'/name/'manifest.json').read_text())['fingerprint']==fp
            assert next(x['sha256'] for x in recipe['inputs'] if x['destination']=='tokenizer')==allocation['tokenizer_sha256']
            for item in recipe['inputs']:
                producer=ROOT/'experiments/records'/item['producer_run'];pi=json.loads((producer/'artifacts.json').read_text());key='base/'+item['destination']
                subset={name[len(key)+1:]:entry for name,entry in pi.items() if name.startswith(key+'/')}
                if key in pi:subset={Path(key).name:pi[key]}
                assert subset and hashlib.sha256(json.dumps(subset,sort_keys=True).encode()).hexdigest()==item['sha256'],'Input provenance mismatch'
                assert json.loads((producer/'archive.json').read_text())['uri']==item['uri']
            normalize=lambda r:[x for x in next(s['args'] for s in r['stages'] if s['name']=='sft') if not x.startswith(('--num-iterations=','--mixture=','--model-tag='))]
            assert '--model-tag='+CONTROL in next(s['args'] for s in recipe['stages'] if s['name']=='sft')
            assert normalize(recipe)==normalize(pr),'Unexpected SFT argument change'
        val=[dict(step=int(s),bpb=float(v)) for s,v in re.findall(r'Step (\d+) \| Validation bpb: ([\d.]+)',log)]
        reports[label]=dict(run_id=rid,source_commit=run['commit'],selected_step=steps,selected_model_sha256=idx[f'base/chatsft_checkpoints/{rid}/model_{steps:06d}.pt']['sha256'],
            final_percent=100*result['summary']['final_score'],families_percent={k:100*v for k,v in result['summary']['families'].items()},
            subsets={k:dict(correct=wins[k],n=counts[k],accuracy_percent=100*wins[k]/counts[k]) for k in counts},budget=result['budget'],
            sft_final_bpb=meta['val_bpb'],bpb_curve=val,last_smoothed_training_loss=float(step_losses[-1][1]),training_minutes=float(re.findall(r'Total training time: ([\d.]+)m',log)[-1]),
            wandb_url=re.findall(r'View run at (\S+)',log)[0])
        checks[label]='All638 IDs/counts/aggregates, source/retained metadata/log/output hashes, official eval config, architecture, resolved batch/context, actual steps/finite losses, optimizer loading, precision/backend and cumulative lineage checked.'
    # The two new jobs share exact inputs and differ only in horizon/run naming.
    recs=[json.loads((ROOT/'experiments/records'/reports[k]['run_id']/'recipe.json').read_text()) for k in ['384','768']]
    assert recs[0]['inputs']==recs[1]['inputs']
    def duration_normalized(recipe):
        return [x for x in next(s['args'] for s in recipe['stages'] if s['name']=='sft') if not x.startswith('--num-iterations=')]
    assert duration_normalized(recs[0])==duration_normalized(recs[1])
    comparisons={}
    for control,variant in [('control','384'),('control','768'),('384','768')]:
        groups={};paired={}
        for key in reports[control]['subsets']:
            ids=[r['id'] for r in suite if r['family']+'/'+r['subset']==key]
            ds=[int(rows[variant][i]['correct'])-int(rows[control][i]['correct']) for i in ids]
            groups[key]=ds;paired[key]=dict(newly_correct=ds.count(1),regressed=ds.count(-1),unchanged=ds.count(0))
        rng=random.Random(0);samples=[]
        for _ in range(10000):samples.append(25*sum(sum(rng.choices(ds,k=len(ds)))/len(ds) for ds in groups.values()))
        samples.sort();comparisons[control+' -> '+variant]=dict(final_change_pp=reports[variant]['final_percent']-reports[control]['final_percent'],paired=paired,paired_problem_bootstrap_95_pp=[samples[249],samples[9749]],replicates=10000,analysis_seed=0,limits='Fixed checkpoints/problem sampling only; excludes SFT/pretraining variance. Old control differs in mixture and duration. No training replicas or multiplicity correction.')
    result=dict(models=reports,comparisons=comparisons,checks=checks,allocation=allocation,review_status='awaiting independent scientific review')
    (out/'comparison_audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(models=reports,comparisons=comparisons),indent=2))

if __name__=='__main__':main()
