"""Matched held-out likelihood probes, not official benchmark scores or training.

Base models: identical source-only pretraining val batches, 524288 positions/source.
SFT models: same first128 validation conversations/source (or all if fewer), each
independently rendered/truncated at1025 and padded; assistant-only loss, no repeats.
These per-conversation probes intentionally differ from native mixed packing.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from scripts.sft_forensics import read_conversations


def conversation_rows(doc, tokenizer):
    if 'messages' not in doc:doc={'messages':[{'role':'user','content':doc['question']},{'role':'assistant','content':doc['answer']}]}
    ids,mask=tokenizer.render_conversation(doc,max_tokens=1025)
    pad=1025-len(ids)
    ids=ids+[tokenizer.get_bos_token_id()]*pad;mask=mask+[0]*pad
    return ids[:-1],[v if flag else -1 for v,flag in zip(ids[1:],mask[1:])]


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--models',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    import torch
    from nanochat.common import compute_init,compute_cleanup,get_base_dir,COMPUTE_DTYPE
    from nanochat.checkpoint_manager import load_model_spec
    from nanochat.dataloader import tokenizing_distributed_data_loader_with_state_bos_bestfit
    from nanochat.loss_eval import evaluate_bpb
    from nanochat.tokenizer import get_token_bytes
    ddp,rank,local,world,device=compute_init('cuda')
    if world!=1:raise ValueError('Single GPU matched probes only')
    base=Path(get_base_dir());specs=json.loads(Path(a.models).read_text());report={};identities={}
    for label,spec in specs.items():
        model,tok,meta=load_model_spec(str(base/spec['directory']),device,phase='eval')
        token_bytes=get_token_bytes(device=device);results={}
        sources=['fineweb','finemath','codeparrot'] if spec['mode']=='base' else ['gsm8k','mbpp','tinygsm_scale','metamathqa','magicoder','smoltalk']
        for source in sources:
            h=hashlib.sha256();counts={'batches':0,'positions':0,'supervised_positions':0,'documents':0}
            if spec['mode']=='base':
                batches=tokenizing_distributed_data_loader_with_state_bos_bestfit(tok,32,1024,'val',[(source,1.)],device='cuda')
                def observed():
                    for x,y,state in batches:
                        h.update(x.cpu().numpy().tobytes());h.update(y.cpu().numpy().tobytes())
                        counts['maximum_reader_epoch']=max(counts.get('maximum_reader_epoch',1),state['sources'][source]['epoch'])
                        counts['batches']+=1;counts['positions']+=y.numel();counts['supervised_positions']+=int((y>=0).sum());yield x,y
                stream=observed();steps=16
            else:
                docs=list(itertools.islice(read_conversations(base/'data/sft'/source/'val.jsonl'),128))
                rows=[conversation_rows(doc,tok) for doc in docs];counts['documents']=len(rows)
                def observed():
                    for i in range(0,len(rows),32):
                        batch=rows[i:i+32];x=torch.tensor([v[0] for v in batch],device=device,dtype=torch.int32);y=torch.tensor([v[1] for v in batch],device=device,dtype=torch.int64)
                        h.update(x.cpu().numpy().tobytes());h.update(y.cpu().numpy().tobytes())
                        counts['batches']+=1;counts['positions']+=y.numel();counts['supervised_positions']+=int((y>=0).sum());yield x,y
                stream=observed();steps=(len(rows)+31)//32
            if not steps:raise ValueError('Empty held-out source')
            with torch.inference_mode():bpb=evaluate_bpb(model,stream,steps,token_bytes)
            key=spec['mode']+'/'+source
            if key in identities and identities[key]!=h.hexdigest():raise ValueError('Probe batch drift across models')
            identities[key]=h.hexdigest();results[source]=dict(bpb=bpb,batch_sha256=h.hexdigest(),**counts)
            print(label,source,json.dumps(results[source]),flush=True)
        report[label]=dict(mode=spec['mode'],step=meta['step'],compute_dtype=str(COMPUTE_DTYPE),sources=results)
        del model;torch.cuda.empty_cache()
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('x') as f:json.dump(dict(models=report,limits=__doc__+' Paired batches checked byte-for-byte within each mode. No optimization, no policy selection and no claim that likelihood implies task correctness.'),f,indent=2);f.write('\n')
    compute_cleanup()


if __name__=='__main__':main()
