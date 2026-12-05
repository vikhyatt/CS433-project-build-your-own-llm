"""Read-only, token-aligned likelihood audit of genuine catalog calculator spans."""
import argparse
import ast
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path

from scripts.experiments import ROOT, digest
from scripts.sft_lr_study import SPEC, read, write


def text_labels(text,ids,tok):
    """Mark the final-answer suffix without re-tokenizing a split BPE boundary."""
    marker=text.rfind('####');boundary=len(text[:marker].encode()) if marker>=0 else None
    labels=[];position=0
    for token in ids:
        raw=tok.enc.decode_single_token_bytes(token);end=position+len(raw)
        labels.append('final_answer' if boundary is not None and end>boundary else 'reasoning_text');position=end
    if position!=len(text.encode()):raise ValueError('Token bytes do not cover original text')
    return labels


def annotated(doc,tok,limit=1025):
    """Reconstruct labels, then require exact identity with native rendering/masks."""
    if [m['role'] for m in doc['messages']]!=['user','assistant']:raise ValueError('Unexpected GSM conversation format')
    ids=[];mask=[];labels=[];calls=[]
    def add(tokens,valid,label):
        tokens=[tokens] if isinstance(tokens,int) else tokens
        ids.extend(tokens);mask.extend([valid]*len(tokens));labels.extend([label]*len(tokens) if isinstance(label,str) else label)
    special=lambda s:tok.encode_special('<|'+s+'|>')
    add(tok.get_bos_token_id(),0,'prompt');add(special('user_start'),0,'prompt');add(tok.encode(doc['messages'][0]['content']),0,'prompt');add(special('user_end'),0,'prompt');add(special('assistant_start'),0,'prompt')
    parts=doc['messages'][1]['content'];parts=[dict(type='text',text=parts)] if isinstance(parts,str) else parts
    for i,part in enumerate(parts):
        tokens=tok.encode(part['text']);kind=part['type']
        if kind=='text':add(tokens,1,text_labels(part['text'],tokens,tok))
        elif kind=='python':
            start=len(ids);add(special('python_start'),1,'call_open')
            categories=[]
            for t in tokens:
                raw=tok.enc.decode_single_token_bytes(t)
                categories.append('expression_operator' if any(bytes([c]) in b'+-*/%' for c in raw) else 'expression_other')
            add(tokens,1,categories);add(special('python_end'),1,'call_close')
            reference=parts[i+1]['text'] if i+1<len(parts) and parts[i+1]['type']=='python_output' else None
            calls.append(dict(start=start,end=len(ids),expression=part['text'],reference_output=reference))
        elif kind=='python_output':
            add(special('output_start'),0,'calculator_output');add(tokens,0,'calculator_output');add(special('output_end'),0,'calculator_output')
        else:raise ValueError('Unknown native part type')
    add(special('assistant_end'),1,'assistant_end')
    native_ids,native_mask=tok.render_conversation(doc,max_tokens=len(ids)+1)
    if ids!=native_ids or mask!=native_mask:raise ValueError('Span observer differs from native tokenizer')
    for call in calls:call['complete_within_context']=call['end']<=limit
    return dict(ids=ids[:limit],mask=mask[:limit],labels=labels[:limit],calls=calls,full_length=len(ids),truncated=len(ids)>limit)


def evaluate_reference(expr,reference):
    from nanochat.engine import use_calculator
    result=use_calculator(expr)
    if result is None:return 'calculator_rejected'
    try:return 'numeric_match' if math.isclose(float(result),float(str(reference).replace(',','')),rel_tol=1e-6,abs_tol=1e-6) else 'numeric_mismatch'
    except (ValueError,TypeError,OverflowError):return 'non_numeric_or_missing_reference'


def inventory(docs,tok):
    counts=Counter();operators=Counter();examples=[]
    for i,doc in enumerate(docs):
        row=annotated(doc,tok);counts['documents']+=1;counts['documents_with_calls']+=bool(row['calls']);counts['truncated_documents']+=row['truncated']
        counts.update({'calls':len(row['calls']),'complete_calls_within_context':sum(c['complete_within_context'] for c in row['calls'])})
        for valid,label in zip(row['mask'],row['labels']):
            counts['retained_'+label]+=1
            if valid:counts['supervised_'+label]+=1
            if label=='calculator_output' and valid:raise ValueError('External calculator result unexpectedly supervised')
        for call in row['calls']:
            status=evaluate_reference(call['expression'],call['reference_output']);counts[status]+=1
            try:
                tree=ast.parse(call['expression'].replace(',',''),mode='eval')
                operators.update(type(n.op).__name__ for n in ast.walk(tree) if isinstance(n,(ast.BinOp,ast.UnaryOp)))
            except (SyntaxError,ValueError,RecursionError):counts['expression_ast_parse_failed']+=1
            if status!='numeric_match' and len(examples)<12:examples.append(dict(row=i,status=status,**call))
    return dict(counts=dict(counts),operator_occurrences=dict(operators),reference_check_examples=examples)


def audit(run_dir):
    import torch
    import torch.nn.functional as F
    from nanochat.common import compute_init,compute_cleanup,get_base_dir
    from nanochat.checkpoint_manager import load_model_spec
    from nanochat.tokenizer import get_tokenizer
    from scripts.sft_forensics import read_conversations
    from scripts.sft_followup_study import assert_native_sources
    assert_native_sources();run=Path(run_dir);base=Path(get_base_dir());spec=read(SPEC)
    _,_,_,world,device=compute_init('cuda')
    if world!=1:raise ValueError('One GPU audit only')
    tok=get_tokenizer();folder=base/'data/sft/gsm8k_full';docs={split:list(read_conversations(folder/(split+'.jsonl'))) for split in ['train','val']}
    prior=read(ROOT/'experiments/records/20261205-vagrawal-likelihood-02-diagnostic-a01/metrics/matched_likelihood.json')
    indices=prior['seen_training_physical_rows_by_control_step200']['gsm8k_full']
    if len(indices)!=64 or len(set(indices))!=64:raise ValueError('Unexpected recorded training sample')
    samples={'train_seen_by200':[docs['train'][i] for i in indices],'internal_heldout':docs['val']}
    inventories={split:inventory(rows,tok) for split,rows in docs.items()}
    prepared={group:[annotated(d,tok) for d in rows] for group,rows in samples.items()};identities={};report={}
    raw=run/'metrics/span_documents.jsonl';raw.parent.mkdir(parents=True,exist_ok=True)
    with raw.open('x') as out:
        for label,entry in spec['calculator_models'].items():
            model,model_tok,meta=load_model_spec(str(base/entry['directory'])+':'+str(entry['step']),device,phase='eval')
            if model_tok.enc.name!=tok.enc.name or model.config.sequence_len!=1024:raise ValueError('Tokenizer/context drift')
            if not all(bool(torch.isfinite(p).all()) for p in model.parameters()):raise ValueError('Nonfinite weights')
            versions=[p._version for p in model.parameters()];groups={}
            for group,rows in prepared.items():
                totals=defaultdict(lambda:dict(tokens=0,nll_sum=0.,top1_correct=0,gold_probability_sum=0.));h=hashlib.sha256();exact=Counter()
                with torch.inference_mode():
                    for start in range(0,len(rows),8):
                        batch=rows[start:start+8];width=max(len(r['ids']) for r in batch)
                        xx=[r['ids']+[tok.get_bos_token_id()]*(width-len(r['ids'])) for r in batch]
                        x=torch.tensor(xx,device=device,dtype=torch.long);h.update(x.cpu().numpy().tobytes())
                        logits=model(x[:,:-1]);gold=x[:,1:];pred=logits.argmax(-1)
                        for j,r in enumerate(batch):
                            pos=[k for k,v in enumerate(r['mask'][1:]) if v];positions=torch.tensor(pos,device=device,dtype=torch.long)
                            lp=logits[j,positions];yy=gold[j,positions];loss=F.cross_entropy(lp,yy,reduction='none');guess=pred[j,positions]
                            document=defaultdict(lambda:dict(tokens=0,nll_sum=0.,top1_correct=0))
                            for name in sorted(set(r['labels'][1:])):
                                flag=torch.tensor([r['labels'][k+1]==name for k in pos],device=device,dtype=torch.bool)
                                n=int(flag.sum())
                                if not n:continue
                                row=dict(tokens=n,nll_sum=float(loss[flag].sum()),top1_correct=int((guess[flag]==yy[flag]).sum()))
                                document[name]=row
                                for k,v in row.items():totals[name][k]+=v
                                totals[name]['gold_probability_sum']+=float(torch.exp(-loss[flag]).sum())
                            for call in r['calls']:
                                if not call['complete_within_context']:continue
                                lo=call['start'];hi=call['end'];match=bool((pred[j,lo-1:hi-1]==gold[j,lo-1:hi-1]).all())
                                exact['complete_calls']+=1;exact['teacher_forced_all_tokens_top1']+=match
                            out.write(json.dumps(dict(model=label,group=group,sample_index=start+j,spans=dict(document)))+'\n')
                        del logits,lp,loss
                identity=h.hexdigest()
                if group in identities and identity!=identities[group]:raise ValueError('Matched audit batch drift')
                identities[group]=identity
                for row in totals.values():row.update(nll_nats_per_token=row['nll_sum']/row['tokens'],top1_accuracy=row['top1_correct']/row['tokens'],mean_gold_probability=row['gold_probability_sum']/row['tokens'])
                groups[group]=dict(documents=len(rows),batch_sha256=identity,spans=dict(totals),calls=dict(exact))
                print(label,group,json.dumps({k:round(v['nll_nats_per_token'],4) for k,v in totals.items()}),flush=True)
            if versions!=[p._version for p in model.parameters()]:raise ValueError('Unexpected policy mutation')
            report[label]=dict(step=entry['step'],groups=groups,weights_finite=True,policy_updates=0)
            del model;torch.cuda.empty_cache()
    write(run/'metrics/calculator_spans.json',dict(models=report,inventory=inventories,train_sample_indices=indices,input_hashes={s:digest(folder/(s+'.jsonl')) for s in docs},raw_document_sha256=digest(raw),source_sha256=digest(Path(__file__)),limits='Read-only teacher-forced diagnostics, not official accuracy or autonomous expression selection. Exact native rendering and target masks verified for every conversation. Operators are lexical token-overlap labels, not a semantic difficulty score. Numeric annotation mismatches may reflect rounding. Training sample is64 actual consumed rows by control200, potentially length biased; full373 internal heldout used. No source text, optimizer, policy, protected files, official prompts/decoding/evaluation changed. No generated training text or Python-contract audit.'))
    compute_cleanup()

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run-dir',required=True);audit(p.parse_args().run_dir)

if __name__=='__main__':main()
