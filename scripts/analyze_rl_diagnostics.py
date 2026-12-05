"""Summarize a sealed read-only RL collapse diagnostic and make scientific plots."""
import argparse
from collections import Counter
import json
from pathlib import Path
import numpy as np

from scripts.experiments import ROOT,digest
from scripts.analyze_research_evidence import paired
from scripts.analyze_rl_curves import rolling


def read(path):return json.loads(Path(path).read_text())
def rows(path):return {r['id']:r for r in map(json.loads,Path(path).read_text().splitlines())}


def summarize(evidence,control):
    metrics=evidence/'metrics';exposure=read(metrics/'exposure_replay.json');probes=read(metrics/'fixed_probes.json')
    summaries={};control_rows=rows(control);official={};outputs={};hashes={}
    spec=read(ROOT/'configs/studies/20261205-rl-collapse-v1.json')
    for label in ['h500','m300','m400','mfinal','hfinal']:
        result=read(metrics/(label+'.json'));out=rows(metrics/(label+'_outputs.jsonl'))
        if len(out)!=638 or set(out)!=set(control_rows):raise ValueError('Official problem coverage changed')
        counts=Counter(r['family']+'/'+r['subset'] for r in out.values() if r['correct'])
        for key,item in result['summary']['subsets'].items():
            if abs(counts[key]/item['n']-item['accuracy'])>1e-12:raise ValueError('Subset counts differ')
        if abs(sum(item['accuracy'] for item in result['summary']['subsets'].values())/4-result['summary']['final_score'])>1e-12:raise ValueError('Score mismatch')
        official[label]=dict(score_percent=100*result['summary']['final_score'],counts=dict(counts),budget=result['budget'],paired_vs_control=paired(control_rows,out))
        entry=spec['models'][label];record=ROOT/'experiments/records'/entry['run_id'];index=read(record/'artifacts.json')
        checkpoint=f"base/chatrl_checkpoints/{entry['run_id']}/model_{entry['step']:06}.pt"
        metadata=checkpoint.replace('/model_','/meta_').replace('.pt','.json')
        if read(record/metadata)['compute_ledger']['train_flops']!=result['budget']['total_flops']:raise ValueError('Checkpoint ledger differs')
        official[label].update(source_run=entry['run_id'],checkpoint_step=entry['step'],weight_sha256=index[checkpoint]['sha256'],metadata_sha256=index[metadata]['sha256'])
        raw=list(map(json.loads,(metrics/(label+'_raw.jsonl')).read_text().splitlines()))
        if len(raw)!=638 or {r['id'] for r in raw}!=set(out):raise ValueError('Raw trace coverage differs')
        stops={}
        for subset in result['summary']['subsets']:
            group=[r for r in raw if out[r['id']]['family']+'/'+out[r['id']]['subset']==subset]
            stops[subset]=dict(n=len(group),mean_completion_tokens=float(np.mean([r['completion_tokens'] for r in group])),
                at_generation_cap=sum(r['inferred_stop_reason']=='token_limit' for r in group),
                mean_prompt_tokens=float(np.mean([r['prompt_tokens'] for r in group])))
        official[label]['raw_generation']=stops
        outputs[label]=out
        for suffix in ['.json','_outputs.jsonl','_raw.jsonl','_alignment.json']:
            path=metrics/(label+suffix);hashes[path.name]=digest(path)
    official['h500']['paired_vs_final']=paired(outputs['hfinal'],outputs['h500'])
    for label,entry in exposure['streams'].items():
        values=entry['rows'];transition=[r for i,r in enumerate(values) if i and r['reader_epoch']!=values[i-1]['reader_epoch']]
        windows={}
        # Fixed broad windows follow the descriptive curve change, not a stopping rule.
        ranges=[(1,100),(250,350),(350,450),(450,550),(600,700),(700,800)] if label=='math50' else [(1,200),(400,550),(600,700),(700,800),(900,1100)]
        for lo,hi in ranges:
            subset=[r for r in values if lo<=r['global_step']<=hi]
            if not subset:continue
            counts=Counter()
            for r in subset:counts.update(r['counts'])
            n=16*len(subset)
            windows[f'{lo}-{hi}']=dict(math_updates=len(subset),mean_batch_reward=float(np.mean([r['reward'] for r in subset])),
                sft_exposure_fractions={k:v/n for k,v in counts.items()},new_to_rl_fraction=sum(r['new_to_rl'] for r in subset)/n,
                mean_prompt_tokens=float(np.mean([r['mean_prompt_tokens'] for r in subset])))
        summaries[label]=dict(total_unique_rl_problems=entry['total_unique_rl_problems'],total_draws=entry['total_draws'],
            transitions=[{k:r[k] for k in ['global_step','math_update','reader_epoch','new_to_rl']} for r in transition],windows=windows)
    for label in ['mfinal','hfinal']:
        alignment=read(metrics/(label+'_alignment.json'))
        if not alignment['reference_available']:raise ValueError('Missing final replay reference')
        official[label]['original_final_replay']=alignment
    for name in ['exposure_replay.json','fixed_probes.json','fixed_probes.jsonl']:
        hashes[name]=digest(metrics/name)
    return dict(official=official,exposure_summary=summaries,sft_counts=exposure['sft_counts'],
        common_math_prefix_problems=exposure['common_math_prefix_problems'],fixed_probes=probes,
        evidence_sha256=hashes,control_output_sha256=digest(control),source_sha256=digest(Path(__file__)),
        limits='Retrospective diagnostic, no policy updates. Small fixed prompt cohorts are not difficulty matched or official scores. Identical prompts/seeds across weights allow within-prompt contrasts. Conditional paired intervals exclude training variance and multiplicity/adaptive selection. Original final selections remain unchanged; independent review pending.')


def plot(evidence,summary,output):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    exposure=read(evidence/'metrics/exposure_replay.json');models=summary['fixed_probes']['models']
    fig,axes=plt.subplots(2,3,figsize=(15,8),layout='constrained')
    for col,label in enumerate(['math50','hybrid50']):
        rr=exposure['streams'][label]['rows'];x=[r['global_step'] for r in rr];ax=axes[0,col]
        ax.plot(x,rolling([r['reward'] for r in rr]),color='#a23b72',label='Math reward')
        ax.plot(x,rolling([r['counts'].get('sft_seen',0)/16 for r in rr]),color='#2478a2',label='Prior SFT-consumed fraction')
        ax.plot(x,rolling([r['new_to_rl']/16 for r in rr]),color='#658d2e',label='First RL presentation fraction')
        for t in summary['exposure_summary'][label]['transitions']:ax.axvline(t['global_step'],color='gray',ls='--',lw=.8)
        ax.set(title=label+': exact native stream replay',xlabel='Global optimizer step',ylabel='25 math-update mean',ylim=(-.03,1.03));ax.legend(fontsize=8)
    for prefix,color in [('m','#a23b72'),('h','#087e8b')]:
        labels=['control']+[k for k in models if k.startswith(prefix)];xx=[0 if k=='control' else models[k]['step'] for k in labels]
        axes[0,2].plot(xx,[models[k]['rl_heldout_assistant_nll'] for k in labels],marker='.',color=color,label='Math-only' if prefix=='m' else 'Hybrid')
        for group,style in [('sft_seen','-'),('sft_unconsumed_train','--'),('rl_heldout',':')]:
            axes[1,0].plot(xx,[models[k]['groups'][group]['sample_reward_mean'] for k in labels],marker='.',color=color,ls=style,label=prefix+' '+group)
        axes[1,1].plot(xx,[np.mean([models[k]['groups'][g]['cap_fraction'] for g in ['sft_seen','sft_unconsumed_train','rl_heldout']]) for k in labels],marker='.',color=color,label='Math-only' if prefix=='m' else 'Hybrid')
    labels=['control']+[k for k in models if k.startswith('h')];xx=[0 if k=='control' else models[k]['step'] for k in labels]
    for group in ['tinygsm','mbpp']:
        axes[1,2].plot(xx,[models[k]['groups'][group]['sample_reward_mean'] for k in labels],marker='.',label=group+' native reward')
    axes[1,2].plot(xx,[models[k]['groups']['mbpp']['all_source_tests_reward_mean'] for k in labels],marker='.',ls='--',label='MBPP all training-source tests')
    axes[0,2].set(title='Same 64 RL-held-out GSM assistant targets',xlabel='Saved RL step (control=0)',ylabel='NLL, nats per supervised token');axes[0,2].legend()
    axes[1,0].set(title='Same math prompts/seeds across weights',xlabel='Saved RL step (control=0)',ylabel='Sample reward (16×16 per cohort)',ylim=(-.03,1.03));axes[1,0].legend(fontsize=7)
    axes[1,1].set(title='Math generations reaching 256-token cap',xlabel='Saved RL step (control=0)',ylabel='Fraction on fixed 48 math prompts',ylim=(-.03,1.03));axes[1,1].legend()
    axes[1,2].set(title='Code training reward versus broader tests',xlabel='Hybrid saved step (control=0)',ylabel='Sample pass fraction',ylim=(-.03,1.03));axes[1,2].legend(fontsize=8)
    for ax in axes.flat:ax.grid(alpha=.15)
    fig.suptitle('Read-only diagnosis: sampler composition, matched prompts and reward shortcuts',fontsize=14)
    fig.savefig(output,dpi=170);plt.close(fig)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--evidence',required=True);p.add_argument('--control',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    evidence=Path(a.evidence);output=Path(a.out);output.mkdir(exist_ok=False,parents=True)
    result=summarize(evidence,Path(a.control));(output/'diagnostic-summary.json').write_text(json.dumps(result,indent=2)+'\n')
    plot(evidence,result,output/'matched-diagnostics.png')
    print(json.dumps({'official':result['official'],'exposure':result['exposure_summary']},indent=2))


if __name__=='__main__':main()
