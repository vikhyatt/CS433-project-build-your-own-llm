"""Reconcile sealed saved-output evidence and conditional paired uncertainty; no models executed."""
import argparse
import ast
from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path
import re
import numpy as np
from scripts.experiments import ROOT,digest
from tasks.eval_suite import load_suite,parse_number

SPEC=ROOT/'configs/studies/20261205-research-diagnostics-v1.json'

def read(p):return json.loads(Path(p).read_text())

def paired(left,right,seed=0,resamples=20000):
    groups={};rng=np.random.default_rng(seed);samples=np.zeros(resamples)
    for key in sorted({r['family']+'/'+r['subset'] for r in left.values()}):
        ids=sorted(i for i,r in left.items() if r['family']+'/'+r['subset']==key)
        diffs=[int(right[i]['correct'])-int(left[i]['correct']) for i in ids]
        counts=[diffs.count(v) for v in [-1,0,1]]
        draws=rng.multinomial(len(ids),np.array(counts)/len(ids),size=resamples)
        samples+=25*(draws[:,2]-draws[:,0])/len(ids)
        groups[key]=dict(n=len(ids),newly_correct=counts[2],regressed=counts[0],unchanged=counts[1],change_pp=100*sum(diffs)/len(ids))
    return dict(change_pp=sum(v['change_pp'] for v in groups.values())/4,
       paired_bootstrap95_pp=np.quantile(samples,[.025,.975]).tolist(),
       equivalence_margin_pp=2,equivalence_within2pp=bool(np.quantile(samples,.025)>-2 and np.quantile(samples,.975)<2),
       subsets=groups,resamples=resamples,analysis_seed=seed,
       limits='Conditional paired stratified problem bootstrap for fixed checkpoints. No training variance or adaptive/multiple-comparison correction. Non-significance is not equivalence or proof of saturation.')

def code_static(text,entry):
    try:tree=ast.parse(text)
    except (SyntaxError,ValueError,TypeError,RecursionError):return dict(syntax_valid=False,required_function=False)
    funcs=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==entry]
    return dict(syntax_valid=True,required_function=bool(funcs),no_return=bool(funcs) and not any(isinstance(n,ast.Return) for n in ast.walk(funcs[0])))

def plot(result,output):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(12,4.3),layout='constrained')
    labels=['coverage384','old768','codeparent','complete','long1109','scale90']
    names=['Coverage SFT384','Old capped SFT768','Code-heavy parent','Complete Magicoder','Coverage SFT1109','75% parent + SFT1109']
    for i,key in enumerate(labels):
        item=result['comparisons']['control768 -> '+key]
        low,high=item['paired_bootstrap95_pp'];delta=item['change_pp']
        axes[0].errorbar(delta,i,xerr=[[delta-low],[high-delta]],fmt='o',capsize=3,color='#226b90')
    axes[0].axvline(0,color='gray',linestyle='--');axes[0].set_yticks(range(len(names)),names)
    axes[0].invert_yaxis();axes[0].set_xlabel('Overall change vs control (percentage points)')
    axes[0].set_title('Task accuracy: fixed-checkpoint paired 95% intervals')
    for key,name in [('control768','Control768'),('long1109','Long1109'),('scale90','75% parent + long1109')]:
        curve=result['models'][key]['logs']['sft']['bpb']
        axes[1].plot([v['step'] for v in curve],[v['bpb'] for v in curve],marker='.',label=name)
    axes[1].set_xlabel('SFT updates');axes[1].set_ylabel('Native held-out bits per byte')
    axes[1].set_title('Likelihood continues improving');axes[1].legend();axes[1].grid(alpha=.2)
    fig.suptitle('Recipe plateau does not establish a model capacity ceiling',fontsize=13)
    fig.savefig(output,dpi=170);plt.close(fig)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--evidence',required=True);p.add_argument('--out',required=True);p.add_argument('--plot',action='store_true');a=p.parse_args()
    evidence=Path(a.evidence);out=Path(a.out);out.mkdir(parents=True,exist_ok=False);spec=read(SPEC)
    suite={r['id']:r for r in load_suite('data/val')};inv=read(evidence/'inventory.json');reports={};allrows={};models={rid:label for label,rid in spec['labels'].items()}
    for i,rid in enumerate(inv):
        label=models.get(rid,'historical_'+str(i));r=ROOT/'experiments/records'/rid;idx=read(r/'artifacts.json');result=read(r/'metrics/final.json');path=evidence/rid/'metrics/final_outputs.jsonl'
        if digest(path)!=idx['metrics/final_outputs.jsonl']['sha256']:raise ValueError('Output hash drift')
        rows=[json.loads(l) for l in path.read_text().splitlines()];by={x['id']:x for x in rows}
        if len(rows)!=638 or set(by)!=set(suite):raise ValueError('Incomplete/duplicate problem outputs')
        counts=Counter();wins=Counter();fail=defaultdict(Counter);difficulty=defaultdict(Counter)
        for x in rows:
            item=suite[x['id']];key=x['family']+'/'+x['subset'];counts[key]+=1;wins[key]+=int(x['correct']);c=fail[key]
            if x['family']=='math':
                c['no_parseable_number']+=parse_number(x['extracted'] or '') is None
                c['wrong_parseable_number']+=not x['correct'] and parse_number(x['extracted'] or '') is not None
                if x['subset']=='arithmetic':
                    strata=['arithmetic/'+x['id'].split('/')[1].split('-')[0],'arithmetic/'+('negative' if parse_number(item['answer'])<0 else 'nonnegative')]
                else:
                    n=len(re.findall(r'-?\d+(?:\.\d+)?',item['question']));strata=['gsm_numeric_literals/'+('<=2' if n<=2 else '3' if n==3 else '>=4')]
            else:
                prop=code_static(x['extracted'] or '',item['entry_point'])
                for k,v in prop.items():c[k]+=v
                c['failed_valid_required_function']+=not x['correct'] and prop['syntax_valid'] and prop['required_function']
                c['failed_syntax_or_interface_flag']+=not x['correct'] and (not prop['syntax_valid'] or not prop['required_function'])
                seen=set()
                try:
                    tests=ast.parse('\n'.join(item.get('visible_tests',[])))
                    for n in ast.walk(tests):
                        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id==item['entry_point']:
                            for v in n.args:
                                if isinstance(v,ast.Constant) and isinstance(v.value,str):seen.add('strings')
                                elif isinstance(v,(ast.List,ast.Tuple)):seen.add('lists')
                                elif isinstance(v,ast.Dict):seen.add('dicts')
                                elif isinstance(v,ast.Constant):seen.add('scalars')
                except (SyntaxError,ValueError):pass
                strata=[x['subset']+'/visible_input_type/'+t for t in sorted(seen or {'unknown'})]
            for g in strata:difficulty[g]['n']+=1;difficulty[g]['correct']+=int(x['correct'])
        for k,v in result['summary']['subsets'].items():
            if counts[k]!=v['n'] or abs(wins[k]/counts[k]-v['accuracy'])>1e-12:raise ValueError('Official count mismatch')
        score=sum(wins[k]/counts[k] for k in counts)/4
        if result['summary']['num_problems']!=638 or abs(score-result['summary']['final_score'])>1e-12:
            raise ValueError('Official overall score mismatch')
        for family in ['math','code']:
            value=sum(wins[k]/counts[k] for k in counts if k.startswith(family+'/'))/2
            if abs(value-result['summary']['families'][family])>1e-12:raise ValueError('Official family score mismatch')
        logs={}
        for name in ['sft','pretrain']:
            p=evidence/rid/'logs'/f'{name}.log'
            if p.exists():
                if digest(p)!=idx['logs/'+name+'.log']['sha256']:raise ValueError('Log hash drift')
                text=p.read_text(errors='replace');curve=[{'step':int(s),'bpb':float(v)} for s,v in re.findall(r'Step (\d+) \| Validation bpb: ([\d.]+)',text)]
                loss=re.findall(r'step (\d+)(?:/\d+)? .*?\| loss: ([\d.]+)',text)
                logs[name]=dict(sha256=digest(p),bpb=curve,last_smoothed_microbatch_loss=float(loss[-1][1]) if loss else None,logged_step_rows=len(loss))
        reports[label]=dict(run_id=rid,final_percent=100*result['summary']['final_score'],subsets={k:dict(correct=wins[k],n=counts[k],percent=100*wins[k]/counts[k]) for k in counts},budget=result['budget'],static_failures={k:dict(v) for k,v in fail.items()},difficulty_proxies={k:dict(v) for k,v in difficulty.items()},logs=logs,output_sha256=digest(path))
        allrows[label]=by
    control='control768';comparisons={}
    for label in allrows:
        if label!=control:comparisons[control+' -> '+label]=paired(allrows[control],allrows[label])
    for l,r in [('old768','control768'),('coverage384','control768'),('long1109','scale90')]:comparisons[l+' -> '+r]=paired(allrows[l],allrows[r])
    modern=list(spec['replay_models']);union={};hard={};churn={}
    for subset in sorted({r['family']+'/'+r['subset'] for r in allrows[control].values()}):
        ids=sorted(i for i,r in allrows[control].items() if r['family']+'/'+r['subset']==subset)
        solved=[i for i in ids if any(allrows[m][i]['correct'] for m in modern)]
        union[subset]=dict(n=len(ids),any_modern_model_correct=len(solved),percent=100*len(solved)/len(ids));hard[subset]=[i for i in ids if i not in set(solved)]
    union['overall_percent']=sum(v['percent'] for v in union.values())/4
    for m in modern:
        churn[m]=dict(new_correct_vs_control=sum(not allrows[control][i]['correct'] and allrows[m][i]['correct'] for i in suite),regressed_vs_control=sum(allrows[control][i]['correct'] and not allrows[m][i]['correct'] for i in suite))
    result=dict(models=reports,comparisons=comparisons,modern_model_churn=churn,
                modern_oracle_union=union,modern_common_unsolved_ids=hard,
                source_code_sha256=digest(Path(__file__)),
                evidence_files_verified=sum(len(v) for v in inv.values()),
                limits='Retrospective25-candidate analysis. Scores are equal-four-subset macro means. Bootstrap intervals condition on fixed weights and problem sample, excluding training variance and adaptive/multiple comparisons. Oracle union is diagnostic only, not an ensemble score or achievable single-model forecast. Static syntax, visible-input and numeric strata are proxies, not gold causal/difficulty labels. Raw generation/actual sandbox errors require the separate diagnostic job.')
    (out/'saved_evidence.json').write_text(json.dumps(result,indent=2)+'\n')
    if a.plot:plot(result,out/'saved-evidence.png')
    print(json.dumps(dict(models=len(reports),primary={k:v for k,v in comparisons.items() if k.split(' -> ')[-1] in modern},oracle=union),indent=2))


if __name__=='__main__':main()
