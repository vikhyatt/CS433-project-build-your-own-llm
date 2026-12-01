"""Audit source compute from consumed packed rows, excluding prefetched batches."""
import argparse
import json
import math
from pathlib import Path
from scripts.experiments import write_json


def audit_checkpoint(meta, weights, steps, batch_size, sequence_len):
    tokens=meta['source_tokens_consumed']
    if set(tokens)!=set(weights) or any(type(v) is not int or v<0 for v in tokens.values()):
        raise ValueError('Invalid consumed source-token counters')
    total=steps*batch_size*sequence_len
    if meta['step']!=steps or sum(tokens.values())!=total:
        raise ValueError('Source-token counters differ from completed optimization steps')
    if meta['batch_size']!=batch_size or meta['max_seq_len']!=sequence_len:
        raise ValueError('Resolved batch/context differs from allocation plan')
    stage=[s for s in meta['compute_ledger']['stages'] if s['stage']=='base_train'][-1]
    if stage.get('source_tokens')!=tokens or stage.get('mixture_unit')!='packed' or stage['tokens']!=total:
        raise ValueError('Source counts differ from checkpoint compute ledger')
    if stage.get('init_from') is not None:
        raise ValueError('Parallel mixture study must start from random initialization')
    norm=sum(weights.values())
    for name,value in tokens.items():
        expected=total*weights[name]/norm
        if abs(value-expected)>sequence_len+1e-6:
            raise ValueError('Source allocation misses its target by more than one row: '+name)
    per_token=stage['flops']/total
    source_flops={name:value*per_token for name,value in tokens.items()}
    if not math.isclose(sum(source_flops.values()),stage['flops'],rel_tol=1e-12):
        raise ValueError('Source FLOPs do not sum to pretraining FLOPs')
    return dict(completed_steps=steps,source_tokens=tokens,source_flops=source_flops,
                source_budget_percent={n:100*v/3e18 for n,v in source_flops.items()},
                pretraining_flops=stage['flops'],row_rounding_tolerance_tokens=sequence_len,
                accounting='Consumed source-homogeneous rows, excluding prefetched batches; BOS/cropped positions included as compute positions.')


def write_audit(path, result):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    write_json(path,result)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run-dir',required=True);p.add_argument('--allocation',required=True);p.add_argument('--output',required=True);args=p.parse_args()
    run=Path(args.run_dir);plan=json.loads(Path(args.allocation).read_text())
    meta=json.loads((run/'base/base_checkpoints'/run.name/f'meta_{plan["pretraining_steps"]:06d}.json').read_text())
    result=audit_checkpoint(meta,plan['source_weights'],plan['pretraining_steps'],plan['batch_size'],plan['sequence_len'])
    if not math.isclose(result['pretraining_flops'],plan['pretraining_flops'],rel_tol=1e-12):
        raise ValueError('Measured pretraining FLOPs differ from the declared design')
    result['requested_source_budget_percent']=plan['requested_source_budget_percent']
    write_audit(args.output,result);print(json.dumps(result,indent=2))


if __name__=='__main__':main()
