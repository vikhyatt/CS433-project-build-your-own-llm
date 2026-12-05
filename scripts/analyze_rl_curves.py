"""Parse sealed native RL logs and plot domain-aware reward/token trajectories."""
import argparse
import csv
import json
import re
from pathlib import Path
import numpy as np
from scripts.experiments import ROOT, digest

PATTERN = re.compile(r'^Step (\d+) \| (math|code) \| mean reward ([\d.]+) \| math ([\deE+.\-]+)/([\deE+.\-]+) code ([\deE+.\-]+)/([\deE+.\-]+) tokens \| ([\d.]+)s$', re.M)


def parse(text):
    rows=[];previous=0.;domain_counts={'math':0,'code':0}
    for m in PATTERN.finditer(text):
        step=int(m[1]);domain=m[2];reward=float(m[3]);math=float(m[4]);code=float(m[6]);total=math+code
        if step!=len(rows)+1 or not 0<=reward<=1 or total<previous:
            raise ValueError('Missing/repeated steps or invalid progress/reward')
        domain_counts[domain]+=1
        rows.append(dict(step=step,domain=domain,reward=reward,math_tokens=math,code_tokens=code,
                         total_tokens=total,domain_update=domain_counts[domain],seconds=float(m[8]),
                         logged_tokens_this_update=total-previous,
                         counted_tokens_per_sequence=(total-previous)/256))
        previous=total
    if not rows:raise ValueError('No native RL progress found')
    return rows


def rolling(values,window=25):
    return [float(np.mean(values[max(0,i-window+1):i+1])) for i in range(len(values))]


def change(rows,domain,increase=False,window=50):
    values=[r for r in rows if r['domain']==domain]
    if len(values)<2*window:return None
    candidates=[]
    for i in range(window,len(values)-window+1):
        before=np.mean([r['reward'] for r in values[i-window:i]])
        after=np.mean([r['reward'] for r in values[i:i+window]])
        candidates.append((after-before,i,float(before),float(after)))
    delta,i,before,after=(max if increase else min)(candidates)
    return dict(global_step=values[i]['step'],domain_update=values[i]['domain_update'],
                math_tokens=values[i]['math_tokens'],total_tokens=values[i]['total_tokens'],
                before_mean=before,after_mean=after,change=delta,window_updates=window,
                limits='Retrospective largest adjacent50-update mean difference; not causal or a training stopping rule.')


def plot(series,output):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,3,figsize=(15,8),layout='constrained')
    for col,label in enumerate(['math50','hybrid50']):
        rows=series[label]['rows']
        for domain,color in [('math','#a23b72'),('code','#087e8b')]:
            part=[r for r in rows if r['domain']==domain]
            if not part:continue
            x=[r['step'] for r in part];y=[r['reward'] for r in part]
            axes[0,col].plot(x,y,color=color,alpha=.17,lw=.7)
            axes[0,col].plot(x,rolling(y),color=color,label=domain+' (25 domain-update mean)')
            axes[1,0].plot([r['math_tokens']/1e6 for r in part],rolling(y),label=label+' '+domain) if domain=='math' else None
            exact=series[label]['checkpoint_interval_lengths'][domain]
            axes[1,1].plot([r['midpoint_step'] for r in exact],[r['tokens_per_sequence'] for r in exact],marker='.',color=color,ls='-' if label=='math50' else '--',label=label+' '+domain)
        axes[0,col].set_title(label+' rewards');axes[0,col].set_ylim(-.03,1.03);axes[0,col].set_xlabel('Global optimizer step');axes[0,col].set_ylabel('Native training reward');axes[0,col].legend(fontsize=8)
        axes[0,2].plot([r['step'] for r in rows],[r['total_tokens']/1e6 for r in rows],label=label+' total')
        axes[1,2].plot([r['step'] for r in rows],[max(0,1-r['total_tokens']/5e7) for r in rows],label=label)
    axes[0,2].set_title('Different token consumption per update');axes[0,2].set_xlabel('Global optimizer step');axes[0,2].set_ylabel('Counted RL tokens (millions)');axes[0,2].legend()
    axes[1,0].set_title('Math reward aligned by math-token exposure');axes[1,0].set_xlabel('Counted math tokens (millions)');axes[1,0].set_ylabel('25 math-update mean reward');axes[1,0].legend(fontsize=8)
    axes[1,1].set_title('Exact checkpoint-interval sequence lengths');axes[1,1].set_xlabel('Global optimizer step (interval midpoint)');axes[1,1].set_ylabel('Counted tokens / sequence, prompts included');axes[1,1].legend(fontsize=8)
    axes[1,2].set_title('Native LR multiplier, reconstructed');axes[1,2].set_xlabel('Global optimizer step');axes[1,2].set_ylabel('1 - counted tokens / target tokens');axes[1,2].legend()
    for ax in axes.flat:ax.grid(alpha=.15)
    fig.suptitle('Native RL50M: raw rewards, within-domain smoothing and token accounting',fontsize=14)
    fig.savefig(output,dpi=170);plt.close(fig)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--evidence',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    out=Path(a.out);out.mkdir(parents=True,exist_ok=False);result={}
    for label in ['math10','hybrid10','math50','hybrid50']:
        rid='20261205-vagrawal-rl-'+label+'-01-integration-a01';record=ROOT/'experiments/records'/rid
        log=Path(a.evidence)/'raw'/label/'logs/rl.log';idx=json.loads((record/'artifacts.json').read_text())
        if digest(log)!=idx['logs/rl.log']['sha256']:raise ValueError('Log hash mismatch')
        rows=parse(log.read_text());selected=json.loads((record/'metrics/selected_checkpoint.json').read_text());stage=selected['compute_ledger']['stages'][-1]
        if rows[-1]['step']!=stage['step']:raise ValueError('Final step differs from checkpoint')
        count={d:sum(r['domain']==d for r in rows) for d in ['math','code']}
        intervals={'math':[],'code':[]};previous_step=0;previous_tokens={'math':0,'code':0}
        for path in sorted((record/'base/chatrl_checkpoints'/rid).glob('meta_*.json')):
            checkpoint_step=int(path.stem.split('_')[-1]);checkpoint=json.loads(path.read_text())['compute_ledger']['stages'][-1]
            for domain in ['math','code']:
                n=sum(r['domain']==domain and previous_step<r['step']<=checkpoint_step for r in rows)
                current=checkpoint[domain+'_tokens']
                if n:intervals[domain].append(dict(midpoint_step=(previous_step+checkpoint_step)/2,
                    start_step=previous_step,end_step=checkpoint_step,domain_updates=n,
                    tokens_per_sequence=(current-previous_tokens[domain])/(256*n)))
                previous_tokens[domain]=current
            previous_step=checkpoint_step
        result[label]=dict(run_id=rid,rows=rows,log_sha256=digest(log),total_updates=len(rows),domain_updates=count,
             checkpoint_interval_lengths=intervals,
             actual_math_tokens=stage['math_tokens'],actual_code_tokens=stage['code_tokens'],
             actual_counted_tokens_per_sequence=(stage['math_tokens']+stage['code_tokens'])/(256*len(rows)),
             counted_tokens_per_sequence_by_domain={d:stage[d+'_tokens']/(256*n) for d,n in count.items() if n},
             largest_math_drop=change(rows,'math'),largest_code_rise=change(rows,'code',True),
             selected_step=selected['step'],checkpoint_sha256=selected['sha256'])
        with (out/(label+'.csv')).open('w') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    report=dict(runs=result,source_sha256=digest(Path(__file__)),limits='Native logs round rewards to3 decimals and cumulative counters to3 significant figures. LR curves use rounded counts; checkpoint-interval sequence lengths and terminal averages use exact checkpoint ledgers. Rolling windows use separate domain updates, not sparse zero-filled W&B series. Change points descriptive/posthoc. No new policy training.')
    (out/'curves.json').write_text(json.dumps(report,indent=2)+'\n');plot(result,out/'reward-curves.png')
    print(json.dumps({k:{j:v[j] for j in ['total_updates','domain_updates','actual_counted_tokens_per_sequence','counted_tokens_per_sequence_by_domain','largest_math_drop','largest_code_rise']} for k,v in result.items()},indent=2))


if __name__=='__main__':main()
