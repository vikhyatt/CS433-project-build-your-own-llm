"""Pass-through observer of the unmodified official evaluator. No generation/scoring changes."""
import argparse
import json
from pathlib import Path
import sys


def capture_rows(prompts,keys,completions,limits,steps,decode):
    active=[i for i,v in enumerate(limits) if v>0]
    if len(active)!=len(steps):raise ValueError('Engine step alignment failed')
    step_map=dict(zip(active,steps));rows=[]
    for i,key in enumerate(keys):
        if len(completions[i])!=1:raise ValueError('Official capture requires one sample')
        ids=completions[i][0];n=step_map.get(i,0)
        stop='no_generation_budget' if limits[i]<=0 else ('terminal_token' if len(ids)<n else ('token_limit' if n>=limits[i] else 'unknown'))
        rows.append(dict(id=key,prompt_tokens=len(prompts[i]),completion_tokens=len(ids),effective_cap=limits[i],decode_steps=n,
            inferred_stop_reason=stop,raw_text=decode(ids),completion_token_ids=ids))
    return rows


def alignment_report(actual,reference):
    drift=[r['id'] for r in actual if r['output']!=reference[r['id']]['output']] if reference is not None else None
    flips=[r['id'] for r in actual if r['correct']!=reference[r['id']]['correct']] if reference is not None else None
    return dict(count=len(actual),reference_available=reference is not None,output_drift_ids=drift,correctness_flip_ids=flips,
        limits='Same checkpoint/settings replay when reference supplied; original scores remain authoritative. Without reference this is a new diagnostic measurement, not an alignment check. Raw traces characterize this generation only.')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model',required=True);p.add_argument('--reference');p.add_argument('--stem',required=True)
    p.add_argument('--max-problems',type=int,default=-1);a=p.parse_args()
    from scripts import evaluate as ev
    from nanochat.compute import INFERENCE_TOKENS_PER_PROBLEM
    stem=Path(a.stem);stem.parent.mkdir(parents=True,exist_ok=True)
    raw_path=Path(str(stem)+'_raw.jsonl');output_path=Path(str(stem)+'_outputs.jsonl')
    if raw_path.exists() or output_path.exists():raise FileExistsError('Fresh diagnostic paths required')
    original_class=ev.MeteredLM
    raw=[]
    class RecordingLM(original_class):
        def generate_many(self,prompts,keys,*args,**kwargs):
            if args:raise ValueError('Unexpected positional generation arguments')
            samples=kwargs.get('num_samples',1);maximum=kwargs.get('max_tokens',256)
            limits=[min(maximum,self.max_seq_len-len(p),(INFERENCE_TOKENS_PER_PROBLEM-self.tokens_by_key.get(k,0)-len(p))//samples) for p,k in zip(prompts,keys)]
            original=self._engine.generate_multi;observed=[]
            def engine(*x,**kw):
                result=original(*x,**kw)
                observed.append((kw['max_tokens'],result[1]))
                return result
            self._engine.generate_multi=engine
            try:result=super().generate_many(prompts,keys,**kwargs)
            finally:self._engine.generate_multi=original
            if any(v>0 for v in limits):
                if len(observed)!=1 or observed[0][0]!=[v for v in limits if v>0]:raise ValueError('Unexpected engine call structure')
                steps=observed[0][1]
            else:steps=[]
            new=capture_rows(prompts,keys,result,limits,steps,self.decode);raw.extend(new)
            with raw_path.open('a') as f:
                for r in new:f.write(json.dumps(r)+'\n')
            return result
    ev.MeteredLM=RecordingLM
    old_argv=sys.argv
    sys.argv=['scripts.evaluate','--model='+a.model,'--suite=data/val','--families=math,code','--batch-size=256',f'--max-problems={a.max_problems}','--device-type=cuda','--output='+str(stem)+'.json','--save-outputs='+str(output_path)]
    try:ev.main()
    finally:sys.argv=old_argv;ev.MeteredLM=original_class
    reference={r['id']:r for line in Path(a.reference).read_text().splitlines() if (r:=json.loads(line))} if a.reference else None
    actual=[json.loads(l) for l in output_path.read_text().splitlines()]
    if {r['id'] for r in raw}!={r['id'] for r in actual}:raise ValueError('Raw capture coverage differs')
    report=alignment_report(actual,reference)
    Path(str(stem)+'_alignment.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))


if __name__=='__main__':main()
