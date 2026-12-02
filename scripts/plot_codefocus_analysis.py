"""Static research figures from committed, audited aggregate JSON only."""
import argparse
import json
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--analysis-dir',required=True);a=p.parse_args();out=Path(a.analysis_dir)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    scores=json.loads((out/'score_lineage_audit.json').read_text());exp=json.loads((out/'exposure_and_allocation.json').read_text())
    pairs=[('webmathcode','codefocus','Raw-code mixture'),('sft384','python384','SFT mixture /384'),('sft768','python768','SFT mixture /768')]
    fig,axes=plt.subplots(1,2,figsize=(12,4.7))
    for i,(left,right,name) in enumerate(pairs):
        axes[0].bar(i-.18,scores['models'][left]['final_percent'],.34,color='#4c78a8',label='Matched control' if i==0 else None)
        axes[0].bar(i+.18,scores['models'][right]['final_percent'],.34,color='#e28b38',label='New treatment' if i==0 else None)
        c=scores['comparisons'][left+' -> '+right];delta=c['final_change_pp'];lo,hi=c['paired_problem_bootstrap_95_pp']
        axes[1].errorbar(delta,i,xerr=[[delta-lo],[hi-delta]],fmt='o',color='#555555',capsize=5)
    axes[0].set_xticks(range(3),[v[2] for v in pairs]);axes[0].set_ylabel('Official overall accuracy (%)');axes[0].legend();axes[0].set_ylim(0,30)
    axes[1].set_yticks(range(3),[v[2] for v in pairs]);axes[1].axvline(0,color='black',lw=1);axes[1].set_xlabel('Treatment minus control (percentage points)');axes[1].set_title('Paired-problem 95% intervals\nFixed checkpoints; excludes training variation')
    for ax in axes:ax.grid(axis='x' if ax==axes[1] else 'y',alpha=.2);ax.set_axisbelow(True)
    fig.tight_layout();fig.savefig(out/'matched_comparisons.png',dpi=180);plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(12,4.5));sources=['gsm8k','metamathqa','tinygsm_scale','magicoder','mbpp','smoltalk'];names=['GSM','MetaMath','TinyGSM','Magicoder','MBPP','Chat'];x=np.arange(6)
    for j,(label,color,title) in enumerate([('original_six','#4c78a8','Original six-source'),('python_focused','#e28b38','Python-focused')]):
        data=exp[label]['horizons']['768']['sources']
        axes[0].bar(x+(j-.5)*.35,[100*data[s]['occupied_share'] for s in sources],.35,color=color,label=title)
        axes[1].bar(x+(j-.5)*.35,[100*data[s]['supervised_share'] for s in sources],.35,color=color,label=title)
    for ax in axes:ax.set_xticks(x,names,rotation=25);ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
    axes[0].set_ylabel('Share of occupied positions (%)');axes[1].set_ylabel('Share of supervised answer targets (%)');axes[0].set_title('Physical source allocation');axes[1].set_title('Actual supervision allocation');axes[0].legend(fontsize=8);fig.tight_layout();fig.savefig(out/'source_allocation.png',dpi=180);plt.close(fig)
    completed=out/'checkpoint_scores.json'
    if completed.exists():
        new=json.loads(completed.read_text());old=Path('experiments/analysis/20261202-four-model-diagnostics/completed_diagnostics.json')
        old=json.loads(old.read_text())['checkpoint_curve'];steps=[200,400,600,768]
        fig,axes=plt.subplots(1,2,figsize=(11,4.5))
        for label,color,title in [('sft768','#4c78a8','Original six-source'),('python768','#e28b38','Python-focused')]:
            final=scores['models'][label];overall=[];python=[]
            for step in steps:
                if step==768:
                    overall.append(final['final_percent']);python.append(final['subsets']['code/python_math']['correct']/2)
                elif label=='sft768':
                    row=old[f'checkpoint_sft768_s{step}'];overall.append(row['final_percent']);python.append(row['correct']['code/python_math']/2)
                else:
                    row=new[f'checkpoint_python768_s{step}'];overall.append(100*row['final_score']);python.append(100*row['subsets']['code/python_math']['accuracy'])
            axes[0].plot(steps,overall,marker='o',color=color,label=title);axes[1].plot(steps,python,marker='o',color=color,label=title)
        axes[0].set_ylabel('Official overall accuracy (%)');axes[1].set_ylabel('Python-math accuracy (%)')
        axes[0].set_title('Aggregate can improve while loss worsens');axes[1].set_title('Late updates can regress a task')
        for ax in axes:ax.set_xlabel('SFT update (768-update horizon)');ax.grid(alpha=.2);ax.legend(fontsize=8)
        fig.tight_layout();fig.savefig(out/'checkpoint_curves.png',dpi=180);plt.close(fig)
    probe=out/'domain_likelihood.json'
    if probe.exists():
        probe=json.loads(probe.read_text())['models'];fig,axes=plt.subplots(1,2,figsize=(11,4.5))
        for j,(label,color,title) in enumerate([('base_control','#4c78a8','Original base'),('base_codefocus','#e28b38','Code-heavy base')]):
            axes[0].bar(np.arange(3)+(j-.5)*.35,[probe[label]['sources'][s]['bpb'] for s in ['fineweb','finemath','codeparrot']],.35,color=color,label=title)
        for j,(label,color,title) in enumerate([('sft768','#4c78a8','Original SFT 768'),('python768','#e28b38','Python-focused 768')]):
            axes[1].bar(np.arange(2)+(j-.5)*.35,[probe[label]['sources'][s]['bpb'] for s in ['magicoder','mbpp']],.35,color=color,label=title)
        axes[0].set_xticks(range(3),['FineWeb','FineMath','CodeParrot']);axes[1].set_xticks(range(2),['Magicoder','MBPP'])
        axes[0].set_title('Raw domain modeling changes\nSame 524,288 positions/source');axes[1].set_title('Code-focused SFT has higher code probe loss\nSame 128 Magicoder /23 MBPP conversations')
        for ax in axes:ax.set_ylabel('Held-out bits per byte (lower is better)');ax.legend(fontsize=8);ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
        fig.tight_layout();fig.savefig(out/'domain_likelihood.png',dpi=180);plt.close(fig)


if __name__=='__main__':main()
