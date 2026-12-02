"""Render diagnostic figures from audited JSON; no model execution."""
import argparse
import json
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--analysis-dir',required=True);a=p.parse_args();out=Path(a.analysis_dir)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    scores=json.loads((out/'score_lineage_audit.json').read_text());static=json.loads((out/'static_failure_summary.json').read_text())
    labels=['webmathcode','scale85','basicfilter','sft384','sft768'];names=['Original SFT85','Scale85 + SFT85','Filtered + SFT85','Six-source SFT384','Six-source SFT768'];colors=['#777777','#b28624','#4c9a78','#397fc0','#8d4bb0']
    fig,ax=plt.subplots(figsize=(11,5));tasks=['math/arithmetic','math/gsm8k_easy','code/python_math','code/mbpp_easy'];x=np.arange(4);width=.16
    for j,label in enumerate(labels):
        y=[scores['models'][label]['subsets'][k]['percent'] for k in tasks];ax.bar(x+(j-2)*width,y,width,color=colors[j],label=names[j])
    ax.set_xticks(x,['Arithmetic\n(n=200)','GSM8K easy\n(n=147)','Python math\n(n=200)','MBPP easy\n(n=91)']);ax.set_ylabel('Official accuracy (%)');ax.set_ylim(0,65);ax.legend(ncol=3,fontsize=8,loc='upper left');ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True);fig.tight_layout();fig.savefig(out/'task_accuracy.png',dpi=180);plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(12,5),gridspec_kw={'width_ratios':[1.1,1]})
    groups=['1dc','2da','2ds','2dm','3da','3ds'];values=np.array([[100*static['models'][label]['difficulty_groups']['arithmetic/'+g]['accuracy'] for g in groups] for label in labels]);im=axes[0].imshow(values,vmin=0,vmax=40,cmap='Blues');axes[0].set_xticks(range(6),['Chain\n13','2D +\n39','2D -\n37','2D ×\n43','3D +\n35','3D -\n33']);axes[0].set_yticks(range(5),names);axes[0].set_title('Arithmetic benchmark groups (%)\nGroup labels, not gold reasoning difficulty')
    for i in range(5):
        for j in range(6):axes[0].text(j,i,f'{values[i,j]:.1f}',ha='center',va='center',fontsize=8,color='black')
    fig.colorbar(im,ax=axes[0],fraction=.045,pad=.02)
    for label in ['sft384','sft768']:
        curve=scores['models'][label]['sft_bpb_curve'];axes[1].plot([v['step'] for v in curve],[v['bpb'] for v in curve],marker='o',label=label,color=colors[labels.index(label)])
    axes[1].set_xlabel('SFT update');axes[1].set_ylabel('Held-out bits per byte');axes[1].set_title('Identical six-source holdout\nLower is better');axes[1].legend();axes[1].grid(alpha=.2);fig.tight_layout();fig.savefig(out/'difficulty_and_loss.png',dpi=180);plt.close(fig)
    completed=out/'completed_diagnostics.json'
    if completed.exists():
        curves=json.loads(completed.read_text())['checkpoint_curve']
        fig,axes=plt.subplots(1,2,figsize=(11,4.5))
        for horizon,steps in [(384,[200,384]),(768,[200,400,600,768])]:
            rows=[curves[f'sft{horizon}' if step==horizon else f'checkpoint_sft{horizon}_s{step}'] for step in steps]
            color=colors[labels.index(f'sft{horizon}')]
            axes[0].plot(steps,[r['final_percent'] for r in rows],marker='o',color=color,label=f'{horizon}-update schedule')
            axes[1].plot(steps,[r['correct']['code/mbpp_easy'] for r in rows],marker='o',color=color,label=f'{horizon}-update schedule')
        axes[0].set_ylabel('Official final score (%)');axes[1].set_ylabel('MBPP correct / 91')
        axes[0].set_title('Aggregate improves late in the longer run');axes[1].set_title('General-code performance fluctuates')
        for ax in axes:
            ax.set_xlabel('SFT update');ax.legend(fontsize=8);ax.grid(alpha=.2)
        axes[1].set_ylim(0,10)
        fig.suptitle('Saved checkpoint diagnostics; schedules differ, no training replicates',fontsize=11)
        fig.tight_layout();fig.savefig(out/'checkpoint_diagnostics.png',dpi=180);plt.close(fig)

if __name__=='__main__':main()
