"""Audit completed mixtures against both web controls using immutable saved evidence."""
import argparse
import ast
from collections import Counter
import json
import hashlib
import math
from pathlib import Path
import random
import re
from scripts.analyze_experiment import audit
from scripts.check_source_allocation import audit_checkpoint
from scripts.experiments import ROOT,digest

IDS=('20261130-vagrawal-baseline-04-baseline-a01','20261201-vagrawal-fineweb8-01-data-a01','20261201-vagrawal-webmath-01-data-a02','20261201-vagrawal-webmathcode-01-data-a02')
LABELS=('baseline','fineweb8','webmath','webmathcode')
PROTECTED=('scripts/evaluate.py','scripts/prepare_data.py','scripts/tok_train.py','scripts/chat_rl.py','solvers/default.py',*[f'nanochat/{n}.py' for n in ('compute','inference','engine','execution','datapipe','tokenizer','optim','rl')],'nanochat/rl_exclude.json','tasks/eval_suite.py',*[f'tasks/{n}.py' for n in ('gsm8k','mbpp','tinygsm','metamath','magicoder','smoltalk')])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for label in LABELS:p.add_argument('--'+label+'-inputs',required=True)
    p.add_argument('--out',required=True);args=p.parse_args();out=Path(args.out);out.mkdir(parents=True,exist_ok=False)
    suite=[json.loads(l) for f in sorted((ROOT/'data/val').glob('*.jsonl')) for l in f.read_text().splitlines() if l.strip()]
    expected={r['id']:r for r in suite};results={};rows={};checks={};reports={}
    baseline=ROOT/'experiments/records'/IDS[0]
    baseline_hashes=json.loads((baseline/'source_hashes.json').read_text())
    bm=json.loads((baseline/'base/chatsft_checkpoints'/IDS[0]/'meta_000085.json').read_text())
    baseline_recipe=json.loads((baseline/'recipe.json').read_text())
    token_sha=next(x['sha256'] for x in baseline_recipe['inputs'] if x['destination']=='tokenizer')
    for label,rid in zip(LABELS,IDS):
        record=ROOT/'experiments/records'/rid;inputs=Path(getattr(args,label+'_inputs'))
        run=json.loads((record/'run.json').read_text());index=json.loads((record/'artifacts.json').read_text());hashes=json.loads((record/'source_hashes.json').read_text())
        assert run['status']=='executed' and run['nproc']==1 and all(x['exit_code']==0 for x in run['stages'])
        for name in (*PROTECTED,'nanochat/gpt.py'):assert hashes[name]==baseline_hashes[name],'Protected source differs: '+name
        for f in (ROOT/'data/val').glob('*.jsonl'):assert hashes[f.relative_to(ROOT).as_posix()]==digest(f)
        for name,item in index.items():
            if (record/name).is_file():assert digest(record/name)==item['sha256'],'Compact artifact mismatch: '+name
        for name in ('logs/pretrain.log','logs/sft.log','metrics/final_outputs.jsonl'):
            assert digest(inputs/name)==index[name]['sha256'],'Raw analysis input mismatch: '+name
        result=json.loads((record/'metrics/final.json').read_text());data=[json.loads(l) for l in (inputs/'metrics/final_outputs.jsonl').read_text().splitlines()]
        budget=result['budget']
        assert budget['within_budget'] and budget['total_flops']<=3e18 and math.isclose(sum(budget[k] for k in ('pretrain_flops','sft_flops','rl_flops')),budget['total_flops'],rel_tol=1e-12)
        counts,wins,_=audit(result,data,suite);assert result['config']==json.loads((baseline/'metrics/final.json').read_text())['config']
        meta=json.loads((record/'base/chatsft_checkpoints'/rid/'meta_000085.json').read_text())
        assert meta['model_config']==bm['model_config'] and meta['batch_size']==512 and meta['max_seq_len']==1024
        ledger=meta['compute_ledger'];assert ledger['stages'][-1]['data']==bm['compute_ledger']['stages'][-1]['data']
        assert meta['step']==85 and meta['user_config']['load_optimizer']==1 and math.isclose(ledger['train_flops'],result['budget']['total_flops'],rel_tol=1e-12)
        recipe=json.loads((record/'recipe.json').read_text());assert next(x['sha256'] for x in recipe['inputs'] if x['destination']=='tokenizer')==token_sha
        assert hashes['uv.lock']==baseline_hashes['uv.lock']
        assert next(s['args'] for s in recipe['stages'] if s['name']=='evaluate')==next(s['args'] for s in baseline_recipe['stages'] if s['name']=='evaluate')
        normalize_sft=lambda r:[a for a in next(s['args'] for s in r['stages'] if s['name']=='sft') if not a.startswith('--model-step=')]
        assert normalize_sft(recipe)==normalize_sft(baseline_recipe)
        for item in recipe['inputs']:
            producer=ROOT/'experiments/records'/item['producer_run']
            pi=json.loads((producer/'artifacts.json').read_text());prefix='base/'+item['destination']+'/'
            subset={name[len(prefix):]:entry for name,entry in pi.items() if name.startswith(prefix)}
            assert subset and hashlib.sha256(json.dumps(subset,sort_keys=True).encode()).hexdigest()==item['sha256'],'Producer input inventory differs'
            assert json.loads((producer/'archive.json').read_text())['uri']==item['uri']
        for stage in ledger['stages']:
            for kind,fs in stage['data'].items():
                for name,fp in fs.items():
                    path=record/'base/data'/('sft' if kind=='sft' else '')/name/'manifest.json'
                    assert json.loads(path.read_text())['fingerprint']==fp
        pre=(inputs/'logs/pretrain.log').read_text();sft=(inputs/'logs/sft.log').read_text();horizon=ledger['stages'][0]['step']
        steps=re.findall(r'step (\d+)/(\d+) .*?loss: ([\d.]+).*?epoch: (.+?) \| total time',pre)
        assert [int(x[0]) for x in steps]==list(range(horizon)) and all(math.isfinite(float(x[2])) for x in steps)
        epochs={n:int(e) for n,e in re.findall(r'(\w+)=(\d+)',steps[-1][3])}
        assert all(e==1 for e in epochs.values())
        assert 'Loaded optimizer state from pretrained checkpoint' in sft and 'torch.bfloat16' in sft and 'SDPA fallback' in sft
        allocation=None
        if label in ('webmath','webmathcode'):
            spec=json.loads((ROOT/f'configs/allocations/20261201-{label}-v1.json').read_text())
            pm=json.loads((record/'base/base_checkpoints'/rid/f'meta_{horizon:06d}.json').read_text())
            allocation=audit_checkpoint(pm,spec['source_weights'],horizon,512,1024)
            actual=json.loads((record/'metrics/source_allocation.json').read_text())
            assert allocation['source_tokens']==actual['source_tokens'] and math.isclose(allocation['pretraining_flops'],spec['pretraining_flops'],rel_tol=1e-12)
        syntax=Counter()
        for r in data:
            if r['family']!='code':continue
            try:t=ast.parse(r['extracted'])
            except (SyntaxError,ValueError,TypeError):syntax[r['subset']+'/invalid_syntax']+=1;continue
            syntax[r['subset']+'/valid_syntax']+=1
            syntax[r['subset']+'/expected_function_present']+=any(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==expected[r['id']]['entry_point'] for n in t.body)
        results[label]=result;rows[label]={r['id']:r for r in data}
        reports[label]=dict(run_id=rid,source_commit=run['commit'],selected_sft_step=85,selected_sft_sha256=index[f'base/chatsft_checkpoints/{rid}/model_000085.pt']['sha256'],
            final_percent=100*result['summary']['final_score'],families_percent={k:100*v for k,v in result['summary']['families'].items()},
            subsets={k:dict(n=counts[k],correct=wins[k],percent=100*wins[k]/counts[k]) for k in counts},budget=result['budget'],
            source_allocation=allocation,final_source_epochs=epochs,steps=horizon,last_smoothed_train_loss=float(steps[-1][2]),
            native_pretraining_val_bpb=re.findall(r'Step (\d+) \| Validation bpb: ([\d.]+)',pre),
            sft_validation_bpb=meta['val_bpb'],sft_initial_bpb=float(re.findall(r'Step 00000 \| Validation bpb: ([\d.]+)',sft)[0]),
            sft_400_problem_diagnostic_percent=float(re.findall(r'FINAL SCORE:\s+([\d.]+)',sft)[-1]),syntax=dict(syntax),
            training_wandb_url=re.findall(r'View run at (\S+)',pre)[0])
        checks[label]='All 638 scores/counts, retained artifacts, raw log/output hashes, protected source/suite, model geometry, tokenizer, SFT data/optimizer loading, ledger fingerprints and finite first-pass steps passed.'
    comparisons={}
    for control,variant in (('baseline','webmath'),('baseline','webmathcode'),('fineweb8','webmath'),('fineweb8','webmathcode'),('webmath','webmathcode')):
        ds={};paired={}
        for key in results[control]['summary']['subsets']:
            ids=[r['id'] for r in suite if r['family']+'/'+r['subset']==key]
            d=[int(rows[variant][i]['correct'])-int(rows[control][i]['correct']) for i in ids];ds[key]=d
            paired[key]=dict(newly_correct=d.count(1),regressed=d.count(-1),unchanged=d.count(0),n=len(d))
        rng=random.Random(0);samples=sorted(25*sum(sum(rng.choices(d,k=len(d)))/len(d) for d in ds.values()) for _ in range(10000))
        comparisons[control+' -> '+variant]=dict(final_change_pp=100*(results[variant]['summary']['final_score']-results[control]['summary']['final_score']),paired=paired,
            paired_problem_bootstrap_95_pp=[samples[249],samples[9749]],bootstrap_replicates=10000,analysis_seed=0,
            limits='Fixed-checkpoint stratified paired problem resampling; not training-run variance, no multiplicity correction or training-replicate evidence.')
    summary=dict(models=reports,comparisons=comparisons,checks=checks,status='executed and mechanically audited; independent scientific review pending')
    (out/'comparison_audit.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(dict(scores={k:v['final_percent'] for k,v in reports.items()},comparisons={k:{n:v[n] for n in ('final_change_pp','paired_problem_bootstrap_95_pp')} for k,v in comparisons.items()}),indent=2))


if __name__=='__main__':main()
