"""Mechanical provenance/score audit and paired comparisons for a diagnostic cohort."""
import argparse
import ast
from collections import Counter
import json
import hashlib
import math
from pathlib import Path
import random
import re
from scripts.experiments import ROOT,digest
from scripts.analyze_experiment import audit
from scripts.report_mixture_results import PROTECTED

CONTROL='20261201-vagrawal-webmathcode-01-data-a02'


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--models',required=True);p.add_argument('--inputs',required=True,help='JSON mapping label to directory containing immutable logs/metrics');p.add_argument('--out',required=True);p.add_argument('--old-code-diagnostics');a=p.parse_args()
    models=json.loads(Path(a.models).read_text());paths=json.loads(Path(a.inputs).read_text());out=Path(a.out);out.mkdir(parents=True,exist_ok=False)
    suite=[json.loads(l) for f in sorted((ROOT/'data/val').glob('*.jsonl')) for l in f.read_text().splitlines() if l.strip()]
    control=ROOT/'experiments/records'/CONTROL;control_hashes=json.loads((control/'source_hashes.json').read_text());control_recipe=json.loads((control/'recipe.json').read_text());parent_meta=json.loads((control/'base/base_checkpoints'/CONTROL/'meta_005176.json').read_text());reference_model=parent_meta['model_config']
    reports={};rows={}
    for label,spec in models.items():
        rid=spec['run_id'];record=ROOT/'experiments/records'/rid;inputs=Path(paths[label]);idx=json.loads((record/'artifacts.json').read_text());h=json.loads((record/'source_hashes.json').read_text());run=json.loads((record/'run.json').read_text());recipe=json.loads((record/'recipe.json').read_text())
        assert run['status']=='executed' and run['nproc']==1 and all(s['exit_code']==0 for s in run['stages'])
        for name in (*PROTECTED,'scripts/chat_sft.py','scripts/base_train.py','nanochat/gpt.py','nanochat/dataloader.py','nanochat/compute_mixture.py','uv.lock'):assert h[name]==control_hashes[name],name
        for f in (ROOT/'data/val').glob('*.jsonl'):assert h[f.relative_to(ROOT).as_posix()]==digest(f)
        for name,e in idx.items():
            if (record/name).is_file():assert digest(record/name)==e['sha256'],(label,name)
        for name in ['logs/sft.log','metrics/final_outputs.jsonl']+(['logs/pretrain.log'] if (inputs/'logs/pretrain.log').exists() else []):assert digest(inputs/name)==idx[name]['sha256'],(label,name)
        for item in recipe['inputs']:
            producer=ROOT/'experiments/records'/item['producer_run']
            pi=json.loads((producer/'artifacts.json').read_text());key='base/'+item['destination']
            # Imported diagnostic admission evidence originates under metrics.
            if item['destination'].startswith('audit/'):
                key='metrics/'+Path(item['destination']).name
            subset={name[len(key)+1:]:entry for name,entry in pi.items() if name.startswith(key+'/')}
            if key in pi:subset={Path(key).name:pi[key]}
            assert subset and hashlib.sha256(json.dumps(subset,sort_keys=True).encode()).hexdigest()==item['sha256'],(label,item['destination'])
            assert json.loads((producer/'archive.json').read_text())['uri']==item['uri']
        result=json.loads((record/'metrics/final.json').read_text());data=[json.loads(l) for l in Path(spec['outputs']).read_text().splitlines()]
        counts,wins,_=audit(result,data,suite);rows[label]={r['id']:r for r in data}
        assert result['config']==json.loads((control/'metrics/final.json').read_text())['config']
        assert next(s['args'] for s in recipe['stages'] if s['name']=='evaluate')==next(s['args'] for s in control_recipe['stages'] if s['name']=='evaluate')
        step=int(next(v.split('=')[1] for s in recipe['stages'] if s['name']=='sft' for v in s['args'] if v.startswith('--num-iterations=')))
        if step==-1:step=85
        meta=json.loads((record/'base/chatsft_checkpoints'/rid/f'meta_{step:06d}.json').read_text());ledger=meta['compute_ledger'];assert meta['step']==step and meta['model_config']==reference_model and meta['batch_size']==512 and meta['device_batch_size']==32 and meta['max_seq_len']==1024
        assert math.isclose(ledger['train_flops'],result['budget']['total_flops'],rel_tol=1e-12) and ledger['train_flops']<=3e18 and result['budget']['within_budget'] and len(ledger['stages'])==2
        assert math.isclose(ledger['stages'][-1]['flops'],step*405721225101312,rel_tol=1e-12)
        for stage in ledger['stages']:
            for kind,fps in stage['data'].items():
                for name,fp in fps.items():
                    has_control_parent=any(a=='--model-tag='+CONTROL for s in recipe['stages'] if s['name']=='sft' for a in s['args'])
                    owner=control if kind=='pretrain' and has_control_parent else record
                    f=owner/'base/data'/('sft' if kind=='sft' else '')/name/'manifest.json'
                    assert json.loads(f.read_text())['fingerprint']==fp,(label,kind,name)
        sft=(inputs/'logs/sft.log').read_text();loss=re.findall(r'step (\d+) .*?loss: ([\d.]+)',sft)
        assert [int(s) for s,v in loss]==list(range(1,step+1)) and all(math.isfinite(float(v)) for s,v in loss)
        assert 'Loaded optimizer state from pretrained checkpoint' in sft and 'torch.bfloat16' in sft and 'SDPA fallback' in sft
        val=[dict(step=int(s),bpb=float(v)) for s,v in re.findall(r'Step (\d+) \| Validation bpb: ([\d.]+)',sft)]
        pre=None
        if (inputs/'logs/pretrain.log').exists():
            text=(inputs/'logs/pretrain.log').read_text();pre_steps=re.findall(r'step (\d+)/(\d+) .*?loss: ([\d.]+).*?epoch: (.+?) \| total time',text)
            horizon=ledger['stages'][0]['step'];assert [int(s) for s,n,v,e in pre_steps]==list(range(horizon)) and all(math.isfinite(float(v)) for s,n,v,e in pre_steps)
            epochs={k:int(v) for k,v in re.findall(r'(\w+)=(\d+)',pre_steps[-1][3])}
            repeat={n for s in recipe['stages'] if s['name']=='pretrain' for arg in s['args'] if arg.startswith('--repeat-sources=') for n in arg.split('=',1)[1].split(',')}
            assert all(e==1 or (name in repeat and e<=2) for name,e in epochs.items())
            pre=dict(steps=horizon,last_epoch=epochs,bpb_curve=[dict(step=int(s),bpb=float(v)) for s,v in re.findall(r'Step (\d+) \| Validation bpb: ([\d.]+)',text)],last_train_loss=float(pre_steps[-1][2]))
        reports[label]=dict(run_id=rid,source_commit=run['commit'],selected_step=step,selected_model_sha256=idx[f'base/chatsft_checkpoints/{rid}/model_{step:06d}.pt']['sha256'],budget=result['budget'],final_percent=100*result['summary']['final_score'],families_percent={k:100*v for k,v in result['summary']['families'].items()},subsets={k:dict(correct=wins[k],n=counts[k],percent=100*wins[k]/counts[k]) for k in counts},sft_bpb_curve=val,sft_last_smoothed_train_loss=float(loss[-1][1]),pretraining=pre,checks='638 scores/IDs, retained evidence/raw hashes, protected/model/train/lock/suite, actual architecture/batches/precision/backend/optimizer/steps, finite logs, stage fingerprints and cumulative ledgers passed')
    comparisons={}
    pairs=[('webmathcode',s) for s in models if s!='webmathcode']
    pairs += [(a,b) for a,b in [('sft384','sft768'),('sft384','python384'),('sft768','python768'),('python384','python768')] if a in models and b in models]
    for left,right in pairs:
        groups={};paired={}
        for key in reports[left]['subsets']:
            ids=[r['id'] for r in suite if r['family']+'/'+r['subset']==key];d=[int(rows[right][i]['correct'])-int(rows[left][i]['correct']) for i in ids]
            groups[key]=d;paired[key]=dict(newly_correct=d.count(1),regressed=d.count(-1),unchanged=d.count(0))
        rng=random.Random(0);bs=sorted(25*sum(sum(rng.choices(v,k=len(v)))/len(v) for v in groups.values()) for _ in range(10000))
        comparisons[left+' -> '+right]=dict(final_change_pp=reports[right]['final_percent']-reports[left]['final_percent'],paired=paired,paired_problem_bootstrap_95_pp=[bs[249],bs[9749]],resamples=10000,analysis_seed=0,limits='Fixed checkpoints/problem sampling only; no training variance. Mixture/duration and source/horizon confounds stated in study; no multiplicity correction.')
    def code_state(row):
        try: tree=ast.parse(row['extracted'] or '')
        except (SyntaxError,ValueError,TypeError):return 'invalid_syntax'
        fn=next((x for x in tree.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef)) and x.name=='solution'),None)
        if fn is None:return 'missing_solution'
        return 'valid_function_with_return' if any(isinstance(x,ast.Return) for x in ast.walk(fn)) else 'no_return'
    old_ex={}
    if a.old_code_diagnostics:
        path=Path(a.old_code_diagnostics)
        oi=json.loads((ROOT/'experiments/records/20261201-vagrawal-erroraudit-01-diagnostic-a01/artifacts.json').read_text())
        assert digest(path)==oi['metrics/code_failures.jsonl']['sha256']
        old_ex={r['id']:r for line in path.read_text().splitlines() if (r:=json.loads(line))['model']=='webmathcode'}
    transitions={}
    for label in models:
        if label=='webmathcode':continue
        fixed=Counter();regressed=Counter();old_errors=Counter()
        for i,row in rows[label].items():
            if row['subset']!='python_math':continue
            old=rows['webmathcode'][i]
            if not old['correct'] and row['correct']:
                fixed[code_state(old)]+=1
                if i in old_ex:old_errors[(old_ex[i]['full']['error'] or 'pass').split(':')[0]]+=1
            if old['correct'] and not row['correct']:regressed[code_state(row)]+=1
        transitions[label]=dict(newly_solved_original_structure=dict(fixed),regressed_new_structure=dict(regressed),newly_solved_old_execution_error=dict(old_errors))
    report=dict(models=reports,comparisons=comparisons,python_math_transitions=transitions,review_status='awaiting independent scientific review')
    (out/'score_lineage_audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:{n:v[n] for n in ['final_change_pp','paired_problem_bootstrap_95_pp']} for k,v in comparisons.items()},indent=2))

if __name__=='__main__':main()
