"""Read-only matched first-expression likelihood and oracle-prefix generation audit."""
import argparse
import ast
from collections import Counter
import json
from pathlib import Path

from scripts.calculator_span_audit import annotated
from scripts.experiments import digest
from scripts.mixture_sweep import fresh_smoke, spec
from scripts.sft_selection_study import read, write


def prepare(doc, tok):
    row=annotated(doc,tok)
    if not row['calls']: return None,'no_call'
    parts=doc['messages'][1]['content']; call=row['calls'][0]
    if not isinstance(parts,list) or len(parts)<2 or parts[0]['type']!='text' or parts[1]['type']!='python':
        return None,'first_call_structure'
    expr=call['expression']; text=parts[0]['text']
    try:
        if not any(isinstance(n,ast.BinOp) for n in ast.walk(ast.parse(expr,mode='eval'))): return None,'not_binary_arithmetic'
    except (SyntaxError,ValueError,RecursionError): return None,'unparseable_expression'
    # Exact contiguous source expression avoids ambiguous whitespace/character alignments.
    if text.count(expr)!=1: return None,'expression_not_unique_literal_in_prior_text'
    q=tok.render_for_completion(doc); start=len(q)
    if row['ids'][:start]!=q: raise ValueError('Native question-prefix mismatch')
    byte_start=len(text[:text.index(expr)].encode()); byte_end=byte_start+len(expr.encode())
    pos=0; intro=[]
    for i,t in enumerate(tok.encode(text)):
        end=pos+len(tok.enc.decode_single_token_bytes(t))
        if end>byte_start and pos<byte_end: intro.append(start+i)
        pos=end
    if not intro or call['start']>512 or len(q)>512: return None,'context_or_alignment'
    if row['truncated'] or not call['complete_within_context']: return None,'reference_truncated'
    conditions=dict(question=q, before_expression=row['ids'][:intro[0]], before_call=row['ids'][:call['start']])
    if any(len(x)>512 for x in conditions.values()): return None,'context_budget'
    return dict(ids=row['ids'], introduction_positions=intro,
        call_positions=list(range(call['start']+1,call['end']-1)), prefixes=conditions,
        reference=doc, expression=expr),None


def audit(run_dir):
    import torch
    import torch.nn.functional as F
    from nanochat.common import compute_init, compute_cleanup, get_base_dir
    from nanochat.checkpoint_manager import load_model_spec
    from nanochat.tokenizer import get_tokenizer
    from nanochat.engine import Engine
    from tasks.eval_suite import extract_math_answer, math_answers_match
    from scripts.sft_forensics import read_conversations
    fresh_smoke(); run=Path(run_dir); base=Path(get_base_dir())
    _,_,_,world,device=compute_init('cuda')
    if world!=1: raise ValueError('One GPU required')
    tok=get_tokenizer(); docs=list(read_conversations(base/'data/sft/gsm8k_full/val.jsonl'))
    rows=[]; excluded=Counter()
    for i,doc in enumerate(docs):
        r,reason=prepare(doc,tok)
        if r is None: excluded[reason]+=1
        else: rows.append(dict(index=i,**r))
    if not rows: raise ValueError('No eligible paired diagnostic rows')
    print('Eligible:',len(rows),'excluded:',dict(excluded),flush=True)
    report={}; raw=run/'metrics/reasoning_generations.jsonl'; raw.parent.mkdir(parents=True,exist_ok=True)
    with raw.open('x') as out:
        for label,entry in spec()['reasoning_models'].items():
            folder=base/entry['directory']; model,_,meta=load_model_spec(str(folder)+':768',device,phase='eval')
            versions=[p._version for p in model.parameters()]
            if model.config.sequence_len!=1024: raise ValueError('Context drift')
            if not all(bool(torch.isfinite(p).all()) for p in model.parameters()): raise ValueError('Nonfinite policy')
            totals={k:dict(tokens=0,nll_sum=0.,top1_correct=0) for k in ('introduction','inside_call')}
            with torch.inference_mode():
                for r in rows:
                    x=torch.tensor([r['ids']],device=device,dtype=torch.long)
                    logits=model(x[:,:-1])
                    for name,key in [('introduction','introduction_positions'),('inside_call','call_positions')]:
                        positions=torch.tensor(r[key],device=device,dtype=torch.long)
                        lp=logits[0,positions-1]; target=x[0,positions]
                        nll=float(F.cross_entropy(lp,target,reduction='sum'))
                        correct=int((lp.argmax(-1)==target).sum())
                        c=totals[name]; c['tokens']+=len(r[key]); c['nll_sum']+=nll; c['top1_correct']+=correct
                        out.write(json.dumps(dict(type='likelihood',model=label,row=r['index'],span=name,tokens=len(r[key]),nll_sum=nll,top1_correct=correct))+'\n')
                    del logits
                engine=Engine(model,tok); scores={}
                for condition in ('question','before_expression','before_call'):
                    count=0; calls=0; extracted=0
                    for lo in range(0,len(rows),256):
                        batch=rows[lo:lo+256]
                        result,steps=engine.generate_multi([r['prefixes'][condition] for r in batch],num_samples=1,max_tokens=512,temperature=0.,top_k=50)
                        for r,samples,decode in zip(batch,result,steps):
                            # Include genuine supplied reasoning for answer extraction, but never supply final answers.
                            prefix=r['prefixes'][condition][len(r['prefixes']['question']):]
                            text=tok.decode(prefix+samples[0]); pred=extract_math_answer(text)
                            refparts=r['reference']['messages'][1]['content']
                            reftext=''.join(p['text'] for p in refparts if p['type']=='text')
                            reference=extract_math_answer(reftext)
                            if reference is None: raise ValueError('Missing original reference answer')
                            correct=math_answers_match(pred,reference); count+=correct; extracted+=pred is not None
                            ncall=samples[0].count(tok.encode_special('<|python_start|>')); calls+=ncall
                            out.write(json.dumps(dict(type='generation',model=label,condition=condition,row=r['index'],
                                prefix_length=len(r['prefixes'][condition]),decode_steps=decode,generated_tokens=samples[0],
                                text=text,prediction=pred,reference=reference,correct=correct,calculator_calls=ncall))+'\n')
                    scores[condition]=dict(correct=count,n=len(rows),accuracy=count/len(rows),answers_extracted=extracted,calculator_calls=calls)
                    print(label,condition,scores[condition],flush=True)
            if versions!=[p._version for p in model.parameters()]: raise ValueError('Unexpected policy mutation')
            for c in totals.values(): c.update(nll_nats_per_token=c['nll_sum']/c['tokens'],top1_accuracy=c['top1_correct']/c['tokens'])
            report[label]=dict(weights_sha256=digest(folder/'model_000768.pt'),likelihood=totals,generation=scores,policy_updates=0)
            del engine,model; torch.cuda.empty_cache()
    write(run/'metrics/reasoning_audit.json',dict(models=report,eligible_rows=[r['index'] for r in rows],excluded=dict(excluded),
        internal_heldout_rows=len(docs),raw_sha256=digest(raw),
        limits='Read-only diagnostic on a pre-outcome-selected internal GSM cohort. Oracle reference reasoning prefixes are not autonomous performance, official638 results or new policy training. Literal expression alignment is selective and can be biased. Same rows/settings in all conditions; no injected tool-opening prompt state. No generated text reused for training.'))
    compute_cleanup()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--run-dir',required=True); audit(p.parse_args().run_dir)
