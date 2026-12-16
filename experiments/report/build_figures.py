"""Rebuild report figures and validated tables from committed experiment evidence."""
from pathlib import Path
import csv
import hashlib
import json
import math
import os
os.environ.setdefault('MPLCONFIGDIR', '/tmp/cs433-report-matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
SUBSETS = ['math/arithmetic','math/gsm8k_easy','code/python_math','code/mbpp_easy']
COLORS = ['#284e66', '#ad733c', '#668c83', '#77708b']
provenance = {}

def read(path):
    p = ROOT/path
    provenance[str(path)] = hashlib.sha256(p.read_bytes()).hexdigest()
    return json.loads(p.read_text())

def validate(m):
    """Reject inconsistent full evaluations before they become paper evidence."""
    def require(condition, message):
        if not condition:
            raise ValueError(message)
    summary = m['summary']
    require(summary['num_problems'] == 638, 'Expected 638 official problems')
    require(set(summary['subsets']) == set(SUBSETS), 'Unexpected official task membership')
    for subset, size in zip(SUBSETS, [200, 147, 200, 91]):
        row = summary['subsets'][subset]
        accuracy = row['accuracy']
        require(row['n'] == size, f'Wrong denominator for {subset}')
        require(math.isfinite(accuracy) and 0 <= accuracy <= 1,
                f'Invalid accuracy for {subset}')
        require(abs(accuracy * size - round(accuracy * size)) < 1e-9,
                f'Accuracy does not represent an integer numerator for {subset}')
    macro = sum(summary['subsets'][name]['accuracy'] for name in SUBSETS) / 4
    require(abs(macro - summary['final_score']) < 1e-12, 'Macro score mismatch')
    for family in ['math', 'code']:
        expected = sum(summary['subsets'][name]['accuracy'] for name in SUBSETS
                       if name.startswith(family + '/')) / 2
        require(abs(summary['families'][family] - expected) < 1e-12,
                f'{family} family score mismatch')
    expected_config = dict(num_samples=1, temperature=0.0, top_k=50,
                           max_new_tokens=512, math_aggregation='first', code_selection='first')
    require(all(m['config'].get(k) == v for k, v in expected_config.items()),
            'Evaluation settings differ from the official comparison settings')
    budget = m['budget']
    stages = [budget[k] for k in ['pretrain_flops', 'sft_flops', 'rl_flops']]
    require(all(math.isfinite(v) and v >= 0 for v in stages), 'Invalid stage FLOPs')
    require(budget['budget_flops'] == 3e18, 'Wrong total budget')
    require(abs(sum(stages) - budget['total_flops']) < 2048, 'Stage FLOPs do not sum')
    require(abs(budget['fraction_of_budget'] - budget['total_flops'] / 3e18) < 1e-12,
            'Budget fraction mismatch')
    return m

def recorded(run):
    return validate(read(f'experiments/records/{run}/metrics/final.json'))

def main():
    plt.rcParams.update({
        'font.family': 'STIXGeneral',
        'font.size': 8.5,
        'axes.titlesize': 9,
        'axes.titleweight': 'normal',
        'axes.titlepad': 9,
        'axes.labelsize': 8.5,
        'axes.labelpad': 5,
        'axes.linewidth': 0.6,
        'axes.edgecolor': '#51565a',
        'axes.spines.top': False,
        'axes.spines.right': False,
        'xtick.labelsize': 8,
        'ytick.labelsize': 8,
        'xtick.major.width': 0.6,
        'ytick.major.width': 0.6,
        'xtick.major.size': 3,
        'ytick.major.size': 3,
        'lines.linewidth': 1.2,
        'legend.fontsize': 7,
        'legend.frameon': False,
        'pdf.fonttype': 42,
        'savefig.facecolor': 'white',
    })

    def save(fig,name):
        fig.savefig(OUT/'figures'/f'{name}.pdf',bbox_inches='tight', metadata={'CreationDate': None, 'ModDate': None})
        fig.savefig(OUT/'figures'/f'{name}.png',dpi=300,bbox_inches='tight')
        plt.close(fig)

    old=recorded('20261201-vagrawal-sftscale-768-sft-a02')
    control=recorded('20261203-vagrawal-coverage768-01-sft-a01')
    long=recorded('20261203-vagrawal-sftlong-01-sft-a01')
    cohorts=read('experiments/final_handoff/pretraining_results.json')
    confirmation=read('experiments/final_handoff/ablation_analysis_20261216.json')
    completed=read('experiments/final_handoff/ablation_status_20261216.json')
    parents=read('experiments/report/parent_results.json')
    submitted=validate(read('experiments/records/20261214-vagrawal-submission-smoke-a02/metrics/rebuild_package.json'))
    additions=read('experiments/report/colleague_evidence_20261216.json')['files']
    for parent in parents.values(): validate(parent)
    def colleague(rep,stem,stage):
        return validate(cohorts[f'20261213-pretraining-{stem}-{rep}-a01']['metrics'][stage])
    fin=colleague('f1','pt25-combine','short_fin');final=colleague('f1','pt25-combine','short_rl')
    finalr=colleague('f1r','pt25-combine','short_rl')
    direct=colleague('f1','pt20-rl','final')

    fig,ax=plt.subplots(1,2,figsize=(7,2.5),layout='constrained')
    labels=['Small SFT pools\n768 updates','Broader SFT data\n768 updates','Broader SFT data\n1109 updates']
    for i,m in enumerate([old,control,long]):
        s=m['summary']['final_score']*100
        ax[0].bar(i,s,color=['#b3bdc5','#276f8e','#409c88'][i],width=.62)
        ax[0].text(i,s+.6,f'{s:.2f}',ha='center')
    ax[0].set(xticks=range(3),xticklabels=labels,ylabel='Validation score (%)',ylim=(0,39),title='(a) Data coverage and SFT duration')
    a=read('experiments/records/20261203-vagrawal-coverage768-01-sft-a01/metrics/final_protocol_audit.json')['coverage']
    b=read('experiments/records/20261203-vagrawal-sftlong-01-sft-a01/metrics/final_protocol_audit.json')['coverage']
    names=['tinygsm_full','metamathqa_full','magicoder_full','smoltalk_full'];y=np.arange(4)
    for i,(audit,color,label) in enumerate([(a,COLORS[0],'768 updates'),(b,COLORS[2],'1109 updates')]):
        vals=[100*audit[n]['unique_rows']/audit[n]['eligible_pool_rows'] for n in names]
        ax[1].barh(y+(i-.5)*.31,vals,height=.29,color=color,label=label)
    ax[1].set(yticks=y,yticklabels=['TinyGSM','MetaMathQA','Magicoder','SmolTalk'],xlim=(0,105),xlabel='Distinct training rows consumed (% of pool)',title='(b) Distinct rows consumed from each source')
    ax[1].legend(loc='upper center',bbox_to_anchor=(.5,-.25),ncol=2);save(fig,'coverage')

    # Keep source-level likelihood probes distinct from autonomous task accuracy.
    likelihood=read('experiments/records/20261205-vagrawal-likelihood-02-diagnostic-a01/metrics/matched_likelihood.json')['models']
    fig,ax=plt.subplots(1,2,figsize=(7,2.5),layout='constrained')
    for i,m in enumerate([old,control,long]):
        score=100*m['summary']['final_score']
        ax[0].bar(i,score,color=['#b3bdc5',COLORS[0],COLORS[2]][i],width=.62)
        ax[0].text(i,score+.6,f'{score:.2f}',ha='center')
    ax[0].set(xticks=range(3),xticklabels=labels,ylabel='Validation score (%)',
              ylim=(0,39),title='(a) Coverage and additional SFT')
    source_names=['gsm8k_full','mbpp_full','tinygsm_full','metamathqa_full','magicoder_full','smoltalk_full']
    reductions=[]
    for name in source_names:
        before=likelihood['control768']['sft_sources'][name]['heldout']
        after=likelihood['long1109']['sft_sources'][name]['heldout']
        assert before['batch_sha256']==after['batch_sha256']
        reductions.append(100*(1-after['nll_nats_per_target']/before['nll_nats_per_target']))
    ax[1].bar(range(6),reductions,color=COLORS[0],width=.65)
    for i,value in enumerate(reductions):ax[1].text(i,value+.2,f'{value:.1f}',ha='center',fontsize=7)
    ax[1].set(xticks=range(6),xticklabels=['GSM8K','MBPP','TinyGSM','MetaMath','Magicoder','SmolTalk'],
              ylim=(0,11),ylabel='Held-out token loss reduction (%)',
              title='(b) Loss change from 768 to 1109 updates')
    ax[1].tick_params(axis='x',labelrotation=30)
    save(fig,'learning_signals')

    fig,ax=plt.subplots(1,2,figsize=(7,2.9),layout='constrained')
    budget=read('experiments/analysis/20261210-budget95-results.json')['models']
    allocation_trials=[]
    for name,m in budget.items():
        if m['budget']['fraction_of_budget'] < .94: continue
        allocation_trials.append(m)
        ax[0].scatter(m['budget']['fraction_of_budget']*100,m['score_percent'],c='#9aa6ae',s=27)
    ax[0].annotate(f"95% budget trials\n({len(allocation_trials)} configurations)",
                   xy=(np.mean([m['budget']['fraction_of_budget']*100 for m in allocation_trials]),
                       np.mean([m['score_percent'] for m in allocation_trials])),
                   xytext=(98.5,38),ha='right',va='bottom',fontsize=7,color='#515d66',
                   arrowprops=dict(arrowstyle='-',color='#87949e',linewidth=.75))
    for m,label,c in [(control,'Earlier SFT recipe',COLORS[0]),(direct,'RL only',COLORS[1]),(fin,'Calculator SFT',COLORS[2]),(final,'Calculator SFT + RL',COLORS[3])]:
        x=100*m['budget']['fraction_of_budget'];y=100*m['summary']['final_score'];ax[0].scatter(x,y,color=c,s=45,zorder=3)
        ax[0].annotate(label,(x,y),xytext=(5,4 if m!=fin else -13),textcoords='offset points',fontsize=7)
    sx=100*submitted['budget']['fraction_of_budget'];sy=100*submitted['summary']['final_score']
    ax[0].scatter(sx,sy,color='#242424',marker='*',s=78,zorder=4)
    ax[0].annotate('Submitted rebuild', (sx,sy), xytext=(35,-15),
                   textcoords='offset points',fontsize=7,color='#242424',
                   arrowprops=dict(arrowstyle='-',color='#777777',linewidth=.6))
    ax[0].set(xlim=(76,100),ylim=(28,56),xlabel='Training compute (% of budget)',ylabel='Validation score (%)',title='(a) Compute allocation and post-training')
    pairs=read('experiments/final_handoff/paired_comparisons.json')
    keys=['finish_vs_direct_rl','rl_after_finish','short_vs_general_after_rl'];ys=np.arange(4)
    for rep,offset,c in [('f1',-.10,COLORS[0]),('f1r',.10,COLORS[1])]:
        for i,k in enumerate(keys):
            v=pairs[f'{rep}:{k}'];d=v['delta_pp'];lo,hi=v['conditional95_pp']
            ax[1].errorbar(d,i+offset,xerr=[[d-lo],[hi-d]],fmt='o' if rep=='f1' else 's',color=c,capsize=2,markersize=4,elinewidth=1,label=('Focused model' if rep=='f1' else 'SFT repeat') if i==0 else None)
    matched=read('experiments/final_handoff/matched_gsm_results.json')['comparisons']['short_rl']
    for value, offset, color in [(matched,-.10,COLORS[0]),
                                (confirmation['comparisons']['f1r_selection:short_rl'],.10,COLORS[1])]:
        d=value['delta_pp'];lo,hi=value['conditional95_pp']
        ax[1].errorbar(d,3+offset,xerr=[[d-lo],[hi-d]],fmt='D',markersize=4,
                       color=color,capsize=2,elinewidth=1)
    ax[1].axvline(0,color='gray',lw=.8,ls='--');ax[1].set(yticks=ys,yticklabels=['Calculator SFT + RL\nvs RL only','RL after calculator SFT\nvs calculator SFT','Calculator vs general SFT\nafter RL','Matched data comparison\nafter RL'],xlabel='Score difference (percentage points)',title='(b) Paired differences and 95% intervals')
    ax[1].invert_yaxis();ax[1].legend(frameon=False,fontsize=7);save(fig,'allocation_ablation')

    fig,ax=plt.subplots(1,2,figsize=(7,2.5),layout='constrained')
    ms=[direct,fin,final];x=np.arange(4)
    for i,(m,name) in enumerate(zip(ms,['RL only','Calculator SFT','Calculator SFT + RL'])):
        vals=[100*m['summary']['subsets'][k]['accuracy'] for k in SUBSETS]
        ax[0].bar(x+(i-1)*.23,vals,width=.22,label=name,color=[COLORS[1],COLORS[2],COLORS[0]][i])
    ax[0].set(xticks=x,xticklabels=['Arithmetic','GSM8K','Python-math','MBPP'],ylim=(0,100),ylabel='Accuracy (%)',title='(a) Focused model: accuracy by task')
    ax[0].legend(frameon=False,fontsize=6.5,loc='upper right')
    checks=read('experiments/analysis/20261213-pt25-audit/checks.json')
    for i,rep in enumerate(['f1','f1r']):
        j=checks[f'20261213-pretraining-pt25-combine-{rep}-a01']
        for k,(stem,desc) in enumerate([('short_fin','Finish'),('short_rl','Finish + RL')]):
            tool=j[stem]['calculator']['arithmetic'];z=i*3+k
            ax[1].bar(z,tool['correct_with_calculator']/2,color=COLORS[0],label='Correct, with call' if z==0 else None)
            ax[1].bar(z,(tool['with_calculator']-tool['correct_with_calculator'])/2,bottom=tool['correct_with_calculator']/2,color='#d3a169',label='Incorrect, with call' if z==0 else None)
            ax[1].bar(z,tool['correct_without_calculator']/2,bottom=tool['with_calculator']/2,color='#95bcaa',label='Correct, no call' if z==0 else None)
            ax[1].bar(z,(200-tool['with_calculator']-tool['correct_without_calculator'])/2,bottom=(tool['with_calculator']+tool['correct_without_calculator'])/2,color='#e3e5e6',label='Incorrect, no call' if z==0 else None)
    ax[1].set(xticks=[0,1,3,4],xticklabels=['Calc. SFT','+ RL','Calc. SFT','+ RL'],ylim=(0,104),ylabel='Arithmetic answers (%)',title='(b) Arithmetic answers and calculator use')
    for center,label in [(.5,'Focused model'),(3.5,'SFT repeat')]:
        ax[1].text(center,-.15,label,transform=ax[1].get_xaxis_transform(),ha='center',va='top',fontsize=8)
    ax[1].legend(frameon=False,fontsize=6.5,ncol=2,loc='upper center',bbox_to_anchor=(.5,-.30));save(fig,'capabilities')

    fig,ax=plt.subplots(1,2,figsize=(7,2.5),layout='constrained')
    fail=read('experiments/final_handoff/calculator_failure_audit.json')
    labels=['Focused model\narithmetic','SFT repeat\narithmetic','Focused model\nGSM8K','SFT repeat\nGSM8K']
    keys=[(rep,sub) for sub in ['arithmetic','gsm8k_easy'] for rep in ['f1','f1r']]
    left=np.zeros(4)
    for field,c,name in [('incorrect_without_call','#a8b3bc','No call'),('incorrect_despite_matching_tool_result',COLORS[1],'Matching tool result, wrong final'),('incorrect_no_matching_tool_result',COLORS[0],'Call without matching result')]:
        vals=[fail[f'20261213-pretraining-pt25-combine-{r}-a01:{s}'].get(field,0) for r,s in keys]
        ax[0].barh(range(4),vals,left=left,color=c,label=name);left+=vals
    ax[0].set(yticks=range(4),yticklabels=labels,xlabel='Incorrect answers (count)',title='(a) Math errors by observed trace');ax[0].invert_yaxis();ax[0].legend(fontsize=6,frameon=False,loc='upper center',bbox_to_anchor=(.5,-.24))
    code=read('experiments/final_handoff/code_trace_audit.json');left=np.zeros(4)
    keys=[(rep,sub) for sub in ['python_math','mbpp_easy'] for rep in ['f1','f1r']]
    for field,c,label in [('parseable_and_has_required_function',COLORS[0],'Valid syntax; required function present'),('syntax_invalid',COLORS[1],'Invalid Python')]:
        vals=[code[f'20261213-pretraining-pt25-combine-{r}-a01:{s}'].get(field,0) for r,s in keys]
        ax[1].barh(range(4),vals,left=left,color=c,label=label);left+=vals
    ax[1].set(yticks=range(4),yticklabels=['Focused model\nPython-math','SFT repeat\nPython-math','Focused model\nMBPP','SFT repeat\nMBPP'],xlabel='Incorrect answers (count)',title='(b) Code errors by static analysis');ax[1].invert_yaxis();ax[1].legend(fontsize=6,frameon=False,loc='upper center',bbox_to_anchor=(.5,-.24));save(fig,'failure_modes')

    # Numeric tables keep raw scores and source paths for every plotted comparison.
    records=[]
    for path in sorted((ROOT/'experiments/records').glob('*/metrics/final.json')):
        if any(s in path.parts[-3] for s in ['smoke','diagnostic','eval']): continue
        m = json.loads(path.read_text())
        if m.get('summary', {}).get('num_problems') != 638:
            continue  # Partial/diagnostic schemas are not full comparison endpoints.
        validate(m)  # Never silently omit a malformed full evaluation.
        read(path.relative_to(ROOT).as_posix())
        records.append((path.parts[-3],path.relative_to(ROOT).as_posix(),m))
    for run,d in cohorts.items():
        for stage,m in d['metrics'].items():records.append((f'{run}/{stage}','experiments/final_handoff/pretraining_results.json',validate(m)))
    for arm in ('short', 'general'):
        run = f'20261214-vagrawal-gsm-{arm}-a02'
        for stage in ('short_fin', 'short_rl'):
            source = f'experiments/records/{run}/metrics/{stage}.json'
            records.append((f'{run}/{stage}', source, validate(read(source))))
    for run, result in sorted(completed.items()):
        for endpoint in result['metrics']:
            source = endpoint['source']
            records.append((f"{run}/{Path(endpoint['metric']).stem}", source, validate(read(source))))
    records.append(('Submitted full rebuild (RL441)',
                    'experiments/records/20261214-vagrawal-submission-smoke-a02/metrics/rebuild_package.json',submitted))
    existing={name for name,_,_ in records}
    remote_prefix='/scratch/amoussi/cs433-llm/'
    for path,entry in sorted(additions.items()):
        metric=entry['value']
        if metric.get('summary',{}).get('num_problems') != 638:
            continue
        relative=path.removeprefix(remote_prefix)
        if relative.startswith('attempts/'):
            run=relative.split('/')[1];stage=Path(relative).stem
            name=run if stage=='final' else f'{run}/{stage}'
        elif relative.startswith('diag/'):
            # The later mix3-f1/f1r files replay the same checkpoints. Count
            # each policy once; retain both raw metrics in the evidence JSON.
            if '/pt29-soup-01/mix3-f1' in relative:
                continue
            name='Exploratory weight average: '+relative.removeprefix('diag/').removesuffix('-eval.json')
        else:
            continue
        if name not in existing:
            records.append((name,'experiments/report/colleague_evidence_20261216.json',validate(metric)))
            existing.add(name)
    interval_rows = [
        ('SFT repeat: selected minus general, calculator SFT 60', 'f1r_selection:short_fin'),
        ('SFT repeat: selected minus general, after 20M RL', 'f1r_selection:short_rl'),
        ('Focused model: selected minus general, after 10M RL', 'f1_selection:rl10'),
        ('Focused model selected: 10M minus 20M RL', 'rl10_minus_rl20:short'),
        ('Focused model general: 10M minus 20M RL', 'rl10_minus_rl20:general'),
        ('Focused model selected: SFT 120 minus 60, before RL', 'finish120_minus_finish60:short'),
        ('Focused model general: SFT 120 minus 60, before RL', 'finish120_minus_finish60:general'),
        ('Focused model selected: SFT 120 minus 60, after 20M RL', 'rl_after120_minus_rl_after60:short'),
        ('Focused model general: SFT 120 minus 60, after 20M RL', 'rl_after120_minus_rl_after60:general'),
        ('Focused model: selected minus general, calculator SFT 120', 'f1_selection:finish120_at120'),
        ('Focused model: selected minus general, calculator SFT 120+20M RL', 'f1_selection:short_rl_at120')]
    with (OUT/'confirmation_intervals.tex').open('w') as stream:
        stream.write('\\begin{tabular}{lrr}\n\\toprule\nContrast & Difference (pp) &95\\% interval\\\\\n\\midrule\n')
        for label,key in interval_rows:
            value=confirmation['comparisons'][key];lo,hi=value['conditional95_pp']
            stream.write(f"{label} & {value['delta_pp']:+.2f} & $[{lo:.2f},{hi:.2f}]$"+r' \\'+'\n')
        stream.write('\\bottomrule\n\\end{tabular}\n')
    previous_ids = set()
    if (OUT/'results.csv').exists():
        with (OUT/'results.csv').open() as stream:
            previous_ids = {row['run'] for row in csv.DictReader(stream)}
    current_ids = {name for name, _, _ in records}
    if len(current_ids) != len(records) or not previous_ids <= current_ids:
        raise ValueError('Duplicate endpoint or loss of previously reported endpoints')

    # Decompose the official macro change; each task receives exactly one quarter.
    contributions = {}
    for rep in ('f1', 'f1r'):
        before = colleague(rep, 'pt20-rl', 'final')
        after = colleague(rep, 'pt25-combine', 'short_rl')
        terms = {}
        for subset in SUBSETS:
            left, right = [m['summary']['subsets'][subset] for m in (before, after)]
            delta = round(right['accuracy'] * right['n']) - round(left['accuracy'] * left['n'])
            terms[subset] = {'net_correct': delta, 'n': left['n'],
                             'macro_contribution_pp': 25 * delta / left['n']}
        total = sum(term['macro_contribution_pp'] for term in terms.values())
        if abs(total - 100 * (after['summary']['final_score'] - before['summary']['final_score'])) > 1e-10:
            raise ValueError('Score contribution terms do not sum to the endpoint difference')
        contributions[rep] = {'contrast': 'short finishing + RL versus direct RL',
                              'subsets': terms, 'delta_pp': total}
    (OUT/'score_contributions.json').write_text(json.dumps(contributions, indent=2)+'\n')
    with (OUT/'results.csv').open('w') as f:
        w=csv.writer(f,lineterminator="\n");w.writerow(['run','source','score_percent','budget_percent','A','G','P','M'])
        for name,source,m in records:
            counts=[round(m['summary']['subsets'][s]['accuracy']*m['summary']['subsets'][s]['n']) for s in SUBSETS]
            w.writerow([name,source,m['summary']['final_score']*100,m['budget']['fraction_of_budget']*100,*counts])
    with (OUT/'full_results.tex').open('w') as f:
        f.write('\\begin{longtable}{p{0.52\\textwidth}rrrrrr}\n\\toprule\nRecorded endpoint & Score & $\\%B$ & A & G & P & M \\\\\n\\midrule\\endhead\n')
        for name,source,m in records:
            clean=name.replace('202612','12/').replace('vagrawal-','').replace('pretraining-','PT-').replace('achkrou-','CA-').replace('_',r'\_')
            counts=[round(m['summary']['subsets'][s]['accuracy']*m['summary']['subsets'][s]['n']) for s in SUBSETS]
            f.write(f'{clean} & {m["summary"]["final_score"]*100:.2f} & {m["budget"]["fraction_of_budget"]*100:.2f} & '+ ' & '.join(map(str,counts))+r' \\'+'\n')
        f.write('\\bottomrule\n\\end{longtable}\n')
    (OUT/'figure_sources.json').write_text(json.dumps(provenance,indent=2)+'\n')
    print(f'Validated {len(records)} source-linked result rows')

    profile=read('experiments/report/source_profile.json')
    fig,ax=plt.subplots(1,2,figsize=(7,2.55),layout='constrained')
    for name,color,label in [('gsm8k_full',COLORS[0],'Full GSM8K train'),('gsm8k_short',COLORS[1],'Selected 1–2 calls')]:
        p=profile[name];n=p['rows'];calls={int(k):v for k,v in p['calculator_calls'].items()}
        offset = -.18 if name=='gsm8k_full' else .18
        ax[0].bar(np.array(sorted(calls))+offset,[calls[k]*100/n for k in sorted(calls)],width=.35,label=f'{label} (n={n:,})',color=color)
        lengths=np.sort(p['assistant_character_lengths']);ax[1].plot(lengths,np.arange(1,n+1)/n,label=f'{label}, median={np.median(lengths):.0f}',color=color)
    ax[0].set(xlabel='Calculator calls in original assistant target',ylabel='Training conversations (%)',title='(a) Calculator calls per conversation',xlim=(-.6,9.6),ylim=(0,100),xticks=range(10));ax[0].legend(fontsize=6.5,frameon=False)
    ax[1].set(xlabel='Original assistant target length (characters)',ylabel='Cumulative fraction',xscale='log',title='(b) Assistant target length');ax[1].legend(fontsize=6.5,frameon=False);save(fig,'source_eda')
    # Selection and dose are distinct questions; all intervals are checkpoint-conditional.
    fig,ax=plt.subplots(1,2,figsize=(7,3),layout='constrained')
    first = read('experiments/final_handoff/matched_gsm_results.json')['comparisons']
    rows=[('Focused model, 60 updates',first['short_fin'],first['short_rl']),
          ('SFT repeat, 60 updates',confirmation['comparisons']['f1r_selection:short_fin'],
           confirmation['comparisons']['f1r_selection:short_rl']),
          ('Focused model, 120 updates',confirmation['comparisons']['f1_selection:finish120_at120'],
           confirmation['comparisons']['f1_selection:short_rl_at120'])]
    for i,(_,before,after) in enumerate(rows):
        for value,offset,color,marker,label in [(before,-.1,COLORS[0],'o','Before RL'),
                                                (after,.1,COLORS[1],'s','After 20M RL')]:
            d=value['delta_pp'];lo,hi=value['conditional95_pp']
            ax[0].errorbar(d,i+offset,xerr=[[d-lo],[hi-d]],fmt=marker,color=color,
                           capsize=2,markersize=4,label=label if i==0 else None)
    ax[0].axvline(0,color='gray',lw=.8,ls='--')
    ax[0].set(yticks=range(3),yticklabels=[r[0] for r in rows],
              xlabel='Selected minus general data (points)',title='(a) Data selection and calculator SFT')
    ax[0].invert_yaxis();ax[0].legend(fontsize=7,loc='lower right')
    for arm,color in [('short',COLORS[0]),('general',COLORS[1])]:
        old_run=f'20261214-vagrawal-gsm-{arm}-a02'
        scores=[100*validate(read(f'experiments/records/{old_run}/metrics/short_fin.json'))['summary']['final_score'],
                confirmation['endpoints'][f'20261215-vagrawal-dose10-{arm}-a02/short_rl']['score_percent'],
                100*validate(read(f'experiments/records/{old_run}/metrics/short_rl.json'))['summary']['final_score']]
        ax[1].plot([0,10,20],scores,'o-',color=color,markersize=4,label='Selected' if arm=='short' else 'General')
        for x,y in zip([0,10,20],scores):ax[1].annotate(f'{y:.2f}',(x,y),xytext=(0,6),
                                                     textcoords='offset points',ha='center',fontsize=7)
    ax[1].set(xticks=[0,10,20],ylim=(37,55),xlabel='Math RL tokens (millions)',
              ylabel='Validation score (%)',title='(b) RL dose after calculator SFT')
    ax[1].legend(fontsize=7,loc='lower right');save(fig,'confirmation_ablation')
    (OUT/'figure_sources.json').write_text(json.dumps(provenance,indent=2)+'\n')


if __name__ == "__main__":
    main()
