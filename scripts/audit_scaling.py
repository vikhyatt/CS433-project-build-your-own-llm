"""Audit recorded baseline/FineWeb-8 scaling metrics and plot their loss/schedules.

No training or evaluation runs. Uses sealed-record metadata and immutable logs.
Example:
 python -m scripts.audit_scaling --baseline-inputs /tmp/cs433-baseline04-analysis \
   --fineweb-inputs /tmp/cs433-fineweb8-analysis --out experiments/analysis/20261201-scaling
"""
import argparse
import ast
from collections import Counter
import json
import math
from pathlib import Path
import re
import statistics
from scripts.analyze_experiment import audit
from scripts.experiments import ROOT,digest

RUNS=('20261130-vagrawal-baseline-04-baseline-a01','20261201-vagrawal-fineweb8-01-data-a01')


def multiplier(step,horizon,warmup=40,warmdown=.65,final=.05):
    tail=round(warmdown*horizon)
    if step<warmup:return (step+1)/warmup
    if step<=horizon-tail:return 1.
    return final+(1-final)*(horizon-step)/tail


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--baseline-inputs',required=True);p.add_argument('--fineweb-inputs',required=True);p.add_argument('--out',required=True)
    args=p.parse_args();out=Path(args.out);out.mkdir(parents=True,exist_ok=False)
    suites=[json.loads(l) for f in sorted((ROOT/'data/val').glob('*.jsonl')) for l in f.read_text().splitlines() if l.strip()]
    suite={r['id']:r for r in suites};reports=[]
    for rid,base,steps in zip(RUNS,(Path(args.baseline_inputs),Path(args.fineweb_inputs)),(2520,5040)):
        record=ROOT/'experiments/records'/rid
        result=json.loads((record/'metrics/final.json').read_text());recipe=json.loads((record/'recipe.json').read_text())
        pre=base/'logs/pretrain.log';sft=base/'logs/sft.log';pred=base/'metrics/final_outputs.jsonl'
        artifacts=json.loads((record/'artifacts.json').read_text())
        for f in (pre,sft,pred):assert digest(f)==artifacts[f.relative_to(base).as_posix()]['sha256']
        rows=[json.loads(l) for l in pred.read_text().splitlines()];audit(result,rows,suites)
        pm=json.loads((record/'base/base_checkpoints'/rid/f'meta_{steps:06d}.json').read_text())
        sm=json.loads((record/'base/chatsft_checkpoints'/rid/'meta_000085.json').read_text())
        text=pre.read_text();stext=sft.read_text()
        counts={k:int(v.replace(',','')) for k,v in re.findall(r'^(wte|value_embeds|lm_head|transformer_matrices|scalars|total)\s+: ([\d,]+)',text,re.M)}
        assert counts['total']==sum(v for k,v in counts.items() if k!='total')
        scaling=counts['transformer_matrices']+counts['lm_head']
        stage=pm['compute_ledger']['stages'][0];tokens=stage['tokens'];flops=stage['flops']
        assert tokens==steps*512*1024 and pm['batch_size']==512 and pm['max_seq_len']==1024
        assert sm['step']==85 and sm['batch_size']==512 and sm['model_config']==pm['model_config']
        val=[(int(s),float(v)) for s,v in re.findall(r'Step (\d+) \| Validation bpb: ([\d.]+)',text)]
        training=re.findall(r'step (\d+)/(\d+) .*?loss: ([\d.]+).*?lrm: ([\d.]+).*?dt: ([\d.]+)ms \| tok/sec: ([\d,]+).*?bf16_mfu: ([\d.]+).*?epoch: (\w+)=([\d]+)',text)
        assert [int(r[0]) for r in training]==list(range(steps))
        assert all(math.isfinite(float(r[2])) and int(r[8])==1 for r in training)
        for r in training:assert abs(float(r[3])-multiplier(int(r[0]),steps))<=.0050001
        mbpp=Counter()
        for row in rows:
            if row['subset']!='mbpp_easy':continue
            try:tree=ast.parse(row['extracted'])
            except (SyntaxError,ValueError,TypeError):mbpp['invalid_syntax']+=1;continue
            mbpp['valid_syntax']+=1
            mbpp['valid_syntax_with_expected_function_name']+=any(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==suite[row['id']]['entry_point'] for n in tree.body)
        reports.append(dict(id=rid,parameter_counts=counts,repository_scaling_parameters=scaling,training_steps=steps,
            batch_sequences=512,context=1024,batch_tokens=524288,microbatch_sequences=32,gradient_accumulation=16,
            training_positions=tokens,encoded_source_counter=sum(pm['dataloader_state_dict']['tokens'].values()),
            positions_per_repository_scaling_parameter=tokens/scaling,positions_per_total_parameter=tokens/counts['total'],
            pretraining_flops=flops,flops_per_position=flops/tokens,web_validation_bpb=val,
            last_smoothed_train_ce_nats=float(training[-1][2]),median_tokens_per_second=statistics.median(int(r[5].replace(',','')) for r in training[10:]),
            median_bf16_mfu_percent=statistics.median(float(r[6]) for r in training[10:]),
            pretraining_logged_seconds=pm['loop_state']['total_training_time'],
            pretraining_stage_seconds=next(s['seconds'] for s in json.loads((record/'run.json').read_text())['stages'] if s['name']=='pretrain'),
            peak_pretraining_memory_mib=re.findall(r'Peak memory usage: ([\d.]+)MiB',text),
            sft_steps=sm['step'],sft_compute_positions=sm['compute_ledger']['stages'][-1]['tokens'],
            sft_flops=result['budget']['sft_flops'],sft_validation_start_bpb=float(re.findall(r'Step 00000 \| Validation bpb: ([\d.]+)',stext)[0]),
            sft_validation_final_bpb=sm['val_bpb'],sft_final_smoothed_train_ce_nats=float(re.findall(r'step \d+ \([\d.]+%\) \| loss: ([\d.]+)',stext)[-1]),
            sft_400_problem_diagnostic_percent=float(re.findall(r'FINAL SCORE:\s+([\d.]+)',stext)[-1]),
            final_638_problem_percent=100*result['summary']['final_score'],budget=result['budget'],mbpp= dict(mbpp),
            pretraining_schedule=dict(warmup_steps=40,warmdown_steps=round(.65*steps),warmdown_start_step=steps-round(.65*steps),final_lr_fraction=.05,
                matrix_peak_lr=.02,embedding_peak_lr=.3,unembedding_peak_lr=.008,scalar_peak_lr=.5,initial_muon_weight_decay=.28,
                nominal_target_tokens_used_by_hyperparameter_heuristics=12*scaling,lr_multiplier_at_step_2500=multiplier(2500,steps)),
            tokenizer_sha256=next(i['sha256'] for i in recipe['inputs'] if i['destination']=='tokenizer'),
            input_sha256={f.relative_to(base).as_posix():digest(f) for f in (pre,sft,pred)}))
    a,b=reports
    summary=dict(runs=reports,loss_reduction_percent=100*(1-b['web_validation_bpb'][-1][1]/a['web_validation_bpb'][-1][1]),
        descriptive_gross_loss_compute_exponent=-math.log(b['web_validation_bpb'][-1][1]/a['web_validation_bpb'][-1][1])/math.log(2),
        exponent_limit='Two endpoints at one model size; includes irreducible/model loss. Not a fitted Chinchilla data exponent or a frontier test.',
        illustrative_data_term_factor_for_doubling_at_beta_point28=2**(-.28),
        illustrative_batch_factor_for_doubling_data_at_exponent_point383=2**.383,
        remaining_same_architecture_token_capacity_under_3e18_after_baseline_sft=math.floor((3e18-b['sft_flops'])/b['flops_per_position']),
        unmeasured=['gradient noise scale','batch-size optimum','training-replicate variance','per-source SFT supervised-token counts','SFT truncation/padding fractions','full task scores before SFT or at intermediate SFT steps','irreducible loss/model-size loss decomposition'],
        status='descriptive research audit; independent scientific review pending; no new training')
    (out/'metrics.json').write_text(json.dumps(summary,indent=2)+'\n')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(11,4))
    for row,label in zip(reports,('Baseline: 2520 updates','FineWeb-8: 5040 updates')):
        val=[(s,v) for s,v in row['web_validation_bpb'] if s>0]
        axes[0].plot([s*524288/1e9 for s,v in val],[v for s,v in val],marker='o',ms=3,label=label)
        xs=list(range(0,row['training_steps'],10))+[row['training_steps']]
        axes[1].plot([s*524288/1e9 for s in xs],[multiplier(s,row['training_steps']) for s in xs],label=label)
    axes[0].set(xlabel='Processed pretraining positions (billions)',ylabel='Held-out bits per byte',title='Same web-validation content; initial random point omitted')
    axes[1].set(xlabel='Processed pretraining positions (billions)',ylabel='Learning-rate multiplier',title='Reconstructed recorded schedules')
    for ax in axes:ax.grid(alpha=.2);ax.legend(fontsize=8)
    fig.tight_layout();fig.savefig(out/'loss_and_schedule.png',dpi=170);plt.close(fig)
    print(json.dumps({k:summary[k] for k in ('loss_reduction_percent','descriptive_gross_loss_compute_exponent','illustrative_batch_factor_for_doubling_data_at_exponent_point383')},indent=2))


if __name__=='__main__':main()
