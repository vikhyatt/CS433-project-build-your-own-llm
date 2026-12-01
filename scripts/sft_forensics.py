"""Measure fixed SFT truncation and replay its exact trusted data generator on CPU."""
import argparse
import ast
import json
from pathlib import Path
from types import SimpleNamespace
from collections import Counter
from scripts.experiments import ROOT,digest


def read_conversations(path):
    # JSONL records end at ASCII newlines; Unicode separators can occur in source text.
    with Path(path).open("rb") as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True);a=p.parse_args()
    import torch
    from nanochat.tokenizer import get_tokenizer
    from nanochat.common import get_base_dir
    from tasks.registry import build_sft_mixture
    tokenizer=get_tokenizer();stats={};root=Path(get_base_dir())/'data/sft'
    for source,weight in [('gsm8k',4),('mbpp',8),('tinygsm',1),('smoltalk',1)]:
        c=Counter()
        for doc in read_conversations(root/source/'train.jsonl'):
            if 'messages' not in doc:doc={'messages':[{'role':'user','content':doc['question']},{'role':'assistant','content':doc['answer']}]}
            ids,mask=tokenizer.render_conversation(doc,max_tokens=10**9)
            c['unique_documents']+=1;c['full_tokens']+=len(ids);c['retained_tokens']+=min(len(ids),1025)
            c['truncated_documents']+=len(ids)>1025;c['full_supervised_targets']+=sum(mask[1:]);c['retained_supervised_targets']+=sum(mask[1:1025])
            c['zero_supervised_after_truncation']+=sum(mask[1:1025])==0
        stats[source]={**dict(c),'declared_epochs':weight};print(source,dict(c),flush=True)
    # Compile only the unchanged, trusted data-generator function; do not import the training entrypoint.
    source_path=ROOT/'scripts/chat_sft.py';tree=ast.parse(source_path.read_text())
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='sft_data_generator_bos_bestfit')
    train,val,_=build_sft_mixture('gsm8k:4,mbpp:8,tinygsm:1,smoltalk:1')
    ns=dict(torch=torch,args=SimpleNamespace(max_seq_len=1024,device_batch_size=32,num_iterations=-1),train_dataset=train,val_dataset=val,
        ddp_rank=0,ddp_world_size=1,grad_accum_steps=16,device=torch.device('cpu'),device_type='cpu',tokenizer=tokenizer,last_step=False,approx_progress=0.,current_epoch=1)
    exec(compile(ast.Module(body=[node],type_ignores=[]),str(source_path),'exec'),ns)
    loader=ns['sft_data_generator_bos_bestfit']('train');x,y=next(loader);c=Counter();step=0
    while not ns['last_step']:
        for _ in range(16):
            c['compute_positions']+=y.numel();c['supervised_positions']+=int((y!=-1).sum());c['zero_supervised_microbatches']+=not bool((y!=-1).any())
            c['padding_target_positions']+=sum(1025-v for v in loader.gi_frame.f_locals['row_lengths'])
            x,y=next(loader)
        step+=1
    if step!=85 or c['compute_positions']!=44564480:raise ValueError('SFT replay differs from recorded updates/positions')
    report=dict(per_source_unique_stats=stats,exact_packing_replay=dict(c,updates=step,supervised_fraction=c['supervised_positions']/c['compute_positions'],padding_fraction=c['padding_target_positions']/c['compute_positions']),
        source_sha256=digest(source_path),limits='No weights or training. Exact CPU replay of fixed data generator counts consumed targets excluding prefetch. Per-source stats concern unique conversations; repetitions are separate weights.')
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
    print(json.dumps(report['exact_packing_replay'],indent=2))


if __name__=='__main__':main()
