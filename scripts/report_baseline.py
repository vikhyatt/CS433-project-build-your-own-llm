"""Reproduce a descriptive baseline report from sealed-record evidence and saved outputs."""
import argparse
import ast
from collections import Counter
import csv
import json
import math
from pathlib import Path
import re
from scripts.analyze_experiment import audit
from scripts.experiments import ROOT, digest


def wilson(k, n):
    z = 1.96
    p = k/n
    mid = (p+z*z/(2*n))/(1+z*z/n)
    half = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return [100*(mid-half),100*(mid+half)]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',required=True)
    p.add_argument('--logs',required=True)
    p.add_argument('--outputs',required=True)
    p.add_argument('--out',required=True)
    args=p.parse_args()
    record,logs,out=map(Path,(args.record,args.logs,args.out))
    out.mkdir(parents=True,exist_ok=False)
    result=json.loads((record/'metrics/final.json').read_text())
    outputs=[json.loads(l) for l in Path(args.outputs).read_text().splitlines()]
    suite=[json.loads(l) for p in sorted((ROOT/'data/val').glob('*.jsonl')) for l in p.read_text().splitlines() if l.strip()]
    counts,wins,indicators=audit(result,outputs,suite)
    official={r['id']:r for r in suite}
    pre=(logs/'pretrain.log').read_text()
    val=[(int(s),float(v)) for s,v in re.findall(r'Step (\d+) \| Validation bpb: ([\d.]+)',pre)]
    train=[(int(s),float(loss),float(dt),int(tps.replace(',','')),int(epoch)) for s,loss,dt,tps,epoch in re.findall(r'step (\d+)/02520 .*?loss: ([\d.]+).*?dt: ([\d.]+)ms \| tok/sec: ([\d,]+).*?epoch: fineweb=(\d+)',pre)]
    if [x[0] for x in train]!=list(range(2520)):
        raise ValueError('Missing, duplicate or skipped baseline training steps')
    if not all(math.isfinite(x[1]) for x in train):
        raise ValueError('Non-finite training losses')
    with (out/'losses.csv').open('w') as f:
        writer=csv.writer(f);writer.writerow(['step','smoothed_train_loss','step_ms','tokens_per_second','fineweb_epoch']);writer.writerows(train)
    syntax={};examples=[]
    for key in sorted(counts):
        counter=Counter()
        selected=[r for r in outputs if f"{r['family']}/{r['subset']}"==key]
        for r in selected:
            if r['family']=='code':
                try:
                    tree=ast.parse(r['extracted'])
                    counter['syntax_valid']+=1
                    entry=official[r['id']]['entry_point']
                    counter['missing_top_level_entry_function']+=not any(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==entry for n in tree.body)
                except (SyntaxError,ValueError):counter['syntax_invalid']+=1
        syntax[key]=dict(counter)
        for r in [r for r in selected if not r['correct']][:3]:
            examples.append(dict(id=r['id'],subset=key,extracted_excerpt=(r.get('extracted') or '')[:400]))
    summary={'source_record':record.name,'input_sha256':{p.name:digest(p) for p in (Path(args.outputs),logs/'pretrain.log',logs/'sft.log',record/'metrics/final.json')},
             'scores_percent':{k:100*wins[k]/counts[k] for k in counts},'counts':dict(counts),'correct':dict(wins),
             'subset_wilson_95_percent':{k:wilson(wins[k],counts[k]) for k in counts},'final_percent':100*result['summary']['final_score'],
             'validation_bpb':val,'training_steps':len(train),'last_train_loss':train[-1][1],'fineweb_epoch_last':train[-1][-1],
             'syntax':syntax,'error_indicators':{k:dict(v) for k,v in indicators.items()},'examples':examples,
             'limits':'Saved outputs are solver-normalized: math reasoning and original code fences are unavailable. Token totals include prompts/tools and cannot diagnose 512-token generation truncation. AST syntax validity does not establish semantic correctness. Wilson intervals concern problem sampling, not training-run variance.'}
    (out/'diagnostics.json').write_text(json.dumps(summary,indent=2)+'\n')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import sys
    summary['analysis_software']={'python':sys.version,'matplotlib':matplotlib.__version__}
    (out/'diagnostics.json').write_text(json.dumps(summary,indent=2)+'\n')
    fig,ax=plt.subplots(1,2,figsize=(10,3.5))
    ax[0].plot([x[0] for x in train],[x[1] for x in train],lw=1);ax[0].set(xlabel='Pretraining step',ylabel='Smoothed training cross-entropy',title='Baseline training loss')
    ax[1].plot([s for s,v in val if s>=250],[v for s,v in val if s>=250],marker='o',lw=1);ax[1].set(xlabel='Pretraining step',ylabel='Held-out bits per byte',title='Validation keeps improving')
    for a in ax:a.grid(alpha=.2)
    fig.tight_layout();fig.savefig(out/'loss_curves.png',dpi=160);plt.close(fig)
    print(json.dumps({k:summary[k] for k in ('final_percent','validation_bpb','syntax','last_train_loss','fineweb_epoch_last')},indent=2))


if __name__=='__main__':main()
