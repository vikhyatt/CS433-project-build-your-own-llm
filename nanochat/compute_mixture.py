"""Opt-in source-homogeneous rows for auditable pretraining compute allocation.

Each length-T row costs the same model FLOPs, regardless of its source. Existing
BOS/best-fit/cropping behavior is reused separately for each source. The default
loader remains unchanged. Counters here include prefetched rows; the training
loop separately records only batches actually used in completed updates.
"""
import torch
from nanochat.common import get_dist_info
from nanochat.dataloader import tokenizing_distributed_data_loader_with_state_bos_bestfit


def compute_mixture_loader(tokenizer, B, T, mixture, device='cuda', resume_state_dict=None,
                           max_source_epochs=1, repeat_sources=(), buffer_size=1000):
    if get_dist_info()[3] != 1:
        raise ValueError('Packed compute allocation currently requires one training GPU/process')
    names=[name for name,_ in mixture]
    if len(set(names))!=len(names) or not names or any(w<=0 for _,w in mixture):
        raise ValueError('Compute mixture needs unique positive-weight sources')
    if not set(repeat_sources).issubset(names):
        raise ValueError('Repeat-source exception is not in the active mixture')
    total_weight=sum(w for _,w in mixture)
    weights={name:w/total_weight for name,w in mixture}
    previous=resume_state_dict or {}
    packed={name:int(previous.get('packed_tokens',{}).get(name,0)) for name in names}
    source_states={name:dict(previous.get('sources',{}).get(name,dict(pq_idx=0,rg_idx=0,epoch=1))) for name in names}
    encoded={name:int(previous.get('encoded_tokens',{}).get(name,0)) for name in names}
    loaders={}
    for name in names:
        resume=None if resume_state_dict is None else dict(sources={name:source_states[name]},tokens={name:encoded[name]})
        loaders[name]=tokenizing_distributed_data_loader_with_state_bos_bestfit(
            tokenizer,1,T,'train',[(name,1.0)],device='cpu',resume_state_dict=resume,
            max_source_epochs=0 if name in repeat_sources else max_source_epochs,buffer_size=buffer_size)
    cuda=device=='cuda'
    cpu=torch.empty(2*B*T,dtype=torch.long,pin_memory=cuda)
    cpu_inputs,cpu_targets=cpu[:B*T].view(B,T),cpu[B*T:].view(B,T)
    gpu=torch.empty_like(cpu,device=device)
    inputs,targets=gpu[:B*T].view(B,T),gpu[B*T:].view(B,T)
    while True:
        batch_tokens={name:0 for name in names}
        for row in range(B):
            total=sum(packed.values())
            name=max(names,key=lambda n:weights[n]*(total+T)-packed[n])
            x,y,state=next(loaders[name])
            cpu_inputs[row].copy_(x[0]);cpu_targets[row].copy_(y[0])
            packed[name]+=T;batch_tokens[name]+=T
            source_states[name]=dict(state['sources'][name]);encoded[name]=state['tokens'][name]
        gpu.copy_(cpu,non_blocking=cuda)
        yield inputs,targets,dict(sources={n:dict(s) for n,s in source_states.items()},
            tokens=dict(encoded),encoded_tokens=dict(encoded),packed_tokens=dict(packed),
            batch_source_tokens=batch_tokens,mixture_unit='packed')
