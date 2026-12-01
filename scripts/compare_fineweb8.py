"""Recompute the fixed baseline/FineWeb-8 paired comparison from saved evidence.

python -m scripts.compare_fineweb8 --control-outputs PATH --inputs PATH --out PATH
Inputs contains immutable logs/{pretrain,sft}.log and metrics/final_outputs.jsonl.
No model runs, scoring changes or new dependencies are involved.
"""
import argparse
import ast
import json
import math
from pathlib import Path
import random
import re
from scripts.analyze_experiment import audit
from scripts.experiments import ROOT, digest

CONTROL='20261130-vagrawal-baseline-04-baseline-a01'
VARIANT='20261201-vagrawal-fineweb8-01-data-a01'


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--control-outputs',required=True);p.add_argument('--inputs',required=True);p.add_argument('--out',required=True)
    args=p.parse_args();inputs=Path(args.inputs);out=Path(args.out);out.mkdir(parents=True,exist_ok=False)
    records=[ROOT/'experiments/records'/rid for rid in (CONTROL,VARIANT)]
    results=[json.loads((r/'metrics/final.json').read_text()) for r in records]
    paths=[Path(args.control_outputs),inputs/'metrics/final_outputs.jsonl']
    rows=[[json.loads(l) for l in path.read_text().splitlines()] for path in paths]
    suite=[json.loads(l) for f in sorted((ROOT/'data/val').glob('*.jsonl')) for l in f.read_text().splitlines() if l.strip()]
    for record,result,data in zip(records,results,rows):
        hashes=json.loads((record/'source_hashes.json').read_text())
        for f in (ROOT/'data/val').glob('*.jsonl'):
            assert hashes[f.relative_to(ROOT).as_posix()]==digest(f),'Evaluation suite drift'
        audit(result,data,suite)
        for name,item in json.loads((record/'artifacts.json').read_text()).items():
            if (record/name).is_file():assert digest(record/name)==item['sha256'],'Compact evidence hash mismatch: '+name
    assert results[0]['config']==results[1]['config'] and results[0]['suite']==results[1]['suite']
    by_id=[{r['id']:r for r in data} for data in rows];paired={};deltas={}
    for subset in sorted(results[0]['summary']['subsets']):
        ids=[r['id'] for r in rows[0] if r['family']+'/'+r['subset']==subset]
        ds=[int(by_id[1][i]['correct'])-int(by_id[0][i]['correct']) for i in ids]
        deltas[subset]=ds
        paired[subset]=dict(n=len(ids),newly_correct=ds.count(1),regressed=ds.count(-1),unchanged=ds.count(0))
    rng=random.Random(0);samples=[]
    for _ in range(10000):samples.append(25*sum(sum(rng.choices(ds,k=len(ds)))/len(ds) for ds in deltas.values()))
    samples.sort()
    pre=(inputs/'logs/pretrain.log').read_text();sft=(inputs/'logs/sft.log').read_text()
    val=[(int(s),float(v)) for s,v in re.findall(r'Step (\d+) \| Validation bpb: ([\d.]+)',pre)]
    steps=re.findall(r'step (\d+)/05040 .*?loss: ([\d.]+).*?epoch: fineweb_expanded=(\d+)',pre)
    assert [int(s) for s,_,_ in steps]==list(range(5040))
    assert all(math.isfinite(float(loss)) and int(epoch)==1 for _,loss,epoch in steps)
    meta=[json.loads((r/'base/chatsft_checkpoints'/r.name/'meta_000085.json').read_text()) for r in records]
    assert meta[0]['model_config']==meta[1]['model_config']
    assert all(m['step']==85 and m['batch_size']==512 and m['max_seq_len']==1024 for m in meta)
    assert meta[0]['compute_ledger']['stages'][-1]['data']==meta[1]['compute_ledger']['stages'][-1]['data']
    for m in meta:
        assert m['user_config']['load_optimizer']==1
    assert 'Loaded optimizer state from pretrained checkpoint' in sft
    recipes=[json.loads((r/'recipe.json').read_text()) for r in records]
    tok=[next(i['sha256'] for i in r['inputs'] if i['destination']=='tokenizer') for r in recipes]
    assert tok[0]==tok[1]
    manifests=[json.loads((records[i]/'base/data'/name/'manifest.json').read_text()) for i,name in enumerate(('fineweb','fineweb_expanded'))]
    val_hashes=[[x['content_sha256'] for x in m['outputs'] if x['file'].startswith('val/')] for m in manifests]
    assert val_hashes[0]==val_hashes[1]
    syntax={}
    for subset in ('python_math','mbpp_easy'):
        for label,data in zip(('baseline','fineweb8'),rows):
            invalid=0
            for r in data:
                if r['family']=='code' and r['subset']==subset:
                    try:ast.parse(r['extracted'])
                    except (SyntaxError,ValueError,TypeError):invalid+=1
            syntax[label+'/'+subset]=invalid
    report=dict(control=CONTROL,variant=VARIANT,input_sha256={str(f):digest(f) for f in paths+[inputs/'logs/pretrain.log',inputs/'logs/sft.log']},
        final_change_percentage_points=100*(results[1]['summary']['final_score']-results[0]['summary']['final_score']),
        paired=paired,paired_problem_bootstrap_95_pp=[samples[249],samples[9749]],bootstrap_replicates=10000,analysis_seed=0,
        uncertainty='Stratified paired problem resampling, fixed checkpoints. Not training-run variance, not proof of repeatable improvement; no training replicates.',
        web_validation_bpb=val,sft_validation_bpb=re.findall(r'Step (\d+) \| Validation bpb: ([\d.]+)',sft),
        web_validation_content_sha256=val_hashes[1],tokenizer_sha256=tok[1],syntax_invalid=syntax,
        checked='All 638 scores, retained artifact hashes, suite hashes, evaluation config, model geometry, batches/context, SFT data, optimizer loading, tokenizer, shared web holdout, 5040 finite-loss first-pass steps.',
        review_status='awaiting independent scientific review')
    (out/'comparison_audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))


if __name__=='__main__':main()
