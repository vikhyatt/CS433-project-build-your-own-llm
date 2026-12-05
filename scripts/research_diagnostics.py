"""Read-only likelihood and native-RL-readiness probes. No weight updates or training data."""
import argparse
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
import hashlib
import itertools
import json
import math
from pathlib import Path
from unittest.mock import patch

from scripts.experiments import ROOT,digest,tree_hash
from scripts.sft_followup_study import assert_native_sources
from scripts.sft_coverage_study import LIMITS,MIXTURE
from scripts.sft_scale_study import TOK_HASH,audit_packing,CoverageCounter
from scripts.sft_forensics import read_conversations

SPEC=ROOT/'configs/studies/20261205-research-diagnostics-v1.json'

def read(p):return json.loads(Path(p).read_text())

def write(p,d):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x') as f:json.dump(d,f,indent=2,allow_nan=False);f.write('\n')

def reward_group(values):
    if not values or any(v not in (0,1,0.,1.) for v in values):raise ValueError('Binary native rewards required')
    p=sum(values)/len(values)
    return dict(samples=len(values),successes=int(sum(values)),mean_reward=p,
                all_zero=p==0,all_one=p==1,mixed=0<p<1,
                advantage_variance=p*(1-p),mean_absolute_advantage=2*p*(1-p))

def conversation_rows(doc,tok):
    ids,mask=tok.render_conversation(doc,max_tokens=1025)
    padding=1025-len(ids);ids=ids+[tok.get_bos_token_id()]*padding;mask=mask+[0]*padding
    return ids[:-1],[v if flag else -1 for v,flag in zip(ids[1:],mask[1:])]

def admission(run_dir):
    from nanochat.common import get_base_dir
    assert_native_sources();base=Path(get_base_dir());run=Path(run_dir)
    if tree_hash(base/'tokenizer')!=TOK_HASH:raise ValueError('Fixed tokenizer drift')
    recipe=read(run/'recipe.json')
    if any(s['module'] in ['scripts.base_train','scripts.chat_sft','scripts.chat_rl'] for s in recipe['stages']):
        raise ValueError('Diagnostic recipes must not update a policy')
    write(run/'metrics/diagnostic_admission.json',dict(native_source='unchanged',tokenizer=TOK_HASH,
         weight_updates=0,training_flops=0,scope='Read-only diagnostics; samples never become SFT data. Original final checkpoint selections unchanged.'))

def matched(output,spec_path=SPEC):
    import torch
    from nanochat.common import compute_init,compute_cleanup,get_base_dir,COMPUTE_DTYPE
    from nanochat.checkpoint_manager import load_model_spec
    from nanochat.tokenizer import get_tokenizer,get_token_bytes
    from nanochat.dataloader import tokenizing_distributed_data_loader_with_state_bos_bestfit
    from nanochat.loss_eval import evaluate_bpb
    ddp,rank,local,world,device=compute_init('cuda')
    if world!=1:raise ValueError('Single GPU diagnostic only')
    base=Path(get_base_dir());spec=read(spec_path);tok=get_tokenizer();sample_ids=defaultdict(list);seen=defaultdict(set)
    original=CoverageCounter.observe
    def observed(self,name,row,step):
        original(self,name,row,step)
        if len(sample_ids[name])<64 and row not in seen[name]:sample_ids[name].append(row);seen[name].add(row)
    # Observe only rows actually packed by the original generator, excluding prefetch.
    with patch.object(CoverageCounter,'observe',observed):
        audit_packing(MIXTURE,tok,horizons=(200,),coverage_limits=LIMITS,source_shares=spec['source_shares'])
    samples={};identities={}
    for source in LIMITS:
        sample_ids[source]=sorted(sample_ids[source])
        wanted=set(sample_ids[source]);train=[];rows=[]
        for i,doc in enumerate(read_conversations(base/'data/sft'/source/'train.jsonl')):
            if i in wanted:train.append(doc)
            if len(train)==len(wanted):break
        val=list(itertools.islice(read_conversations(base/'data/sft'/source/'val.jsonl'),128))
        if len(train)<32 or not val:raise ValueError('Insufficient matched sample: '+source)
        samples[source]={'seen_train':list(map(lambda d:conversation_rows(d,tok),train)),
                         'heldout':list(map(lambda d:conversation_rows(d,tok),val))}
    report={'models':{},'seen_training_physical_rows_by_control_step200':dict(sample_ids),
            'limits':'Same fixed examples/batches across weights. Train rows were actually packed by the common control stream by step200; parents have no SFT exposure. First128 internal-heldout rows per source (all if fewer). Native packing early rows may be length-biased. No gradient/update. No changed-source selection models included because holdouts can overlap their training. Likelihood is not task accuracy.'}
    for label,entry in spec['likelihood_models'].items():
        model,tok,meta=load_model_spec(str(base/entry['directory'])+':'+str(entry['step']),device,phase='eval')
        before=[p._version for p in model.parameters()];tb=get_token_bytes(device=device);result={}
        for source,partitions in samples.items():
            result[source]={}
            for split,rows in partitions.items():
                h=hashlib.sha256();nats=0.;targets=0;byte_nats=0.;byte_count=0;per_doc=[]
                with torch.inference_mode():
                    for i in range(0,len(rows),16):
                        batch=rows[i:i+16];x=torch.tensor([r[0] for r in batch],device=device,dtype=torch.int32);y=torch.tensor([r[1] for r in batch],device=device,dtype=torch.int64)
                        h.update(x.cpu().numpy().tobytes());h.update(y.cpu().numpy().tobytes())
                        losses=model(x,y,loss_reduction='none').view_as(y);valid=y>=0;bytes_=torch.where(valid,tb[y.clamp_min(0)],0)
                        for j in range(len(batch)):
                            nt=int(valid[j].sum());total=float((losses[j]*valid[j]).sum())
                            if nt:per_doc.append(total/nt)
                        nats+=float((losses*valid).sum());targets+=int(valid.sum())
                        byte_nats+=float((losses*(bytes_>0)).sum());byte_count+=int(bytes_.sum())
                key=source+'/'+split
                if key in identities and identities[key]!=h.hexdigest():raise ValueError('Matched batch drift')
                identities[key]=h.hexdigest()
                result[source][split]=dict(documents=len(rows),supervised_targets=targets,nll_nats_per_target=nats/targets,
                     bpb=byte_nats/(math.log(2)*byte_count),batch_sha256=h.hexdigest(),per_document_nll=per_doc)
        pre={}
        if entry['mode']=='base':
            for source in ['fineweb','finemath','codeparrot']:
                stream=tokenizing_distributed_data_loader_with_state_bos_bestfit(tok,32,1024,'val',[(source,1.)],device='cuda');h=hashlib.sha256();epochs=[]
                def batches():
                    for x,y,state in stream:
                        h.update(x.cpu().numpy().tobytes());h.update(y.cpu().numpy().tobytes());epochs.append(state['sources'][source]['epoch']);yield x,y
                with torch.inference_mode():bpb=evaluate_bpb(model,batches(),16,tb)
                key='base/'+source
                if key in identities and identities[key]!=h.hexdigest():raise ValueError('Pretraining heldout batch drift')
                identities[key]=h.hexdigest();pre[source]=dict(bpb=bpb,positions=524288,batch_sha256=h.hexdigest(),maximum_reader_epoch=max(epochs))
        if before!=[p._version for p in model.parameters()]:raise ValueError('Unexpected parameter mutation')
        report['models'][label]=dict(step=meta['step'],mode=entry['mode'],compute_dtype=str(COMPUTE_DTYPE),sft_sources=result,pretraining_sources=pre,weight_updates=0)
        print('Matched likelihood:',label,json.dumps({s:{k:round(v['bpb'],5) for k,v in p.items()} for s,p in result.items()}),flush=True)
        del model;torch.cuda.empty_cache()
    # Observe preserved parent optimizer group metadata without constructing updates.
    report['parent_optimizer_metadata']={}
    for label,path in spec.get('optimizer_inputs',{}).items():
        state=torch.load(base/path,map_location='cpu',weights_only=False)
        def plain(v):
            if torch.is_tensor(v):return float(v) if v.numel()==1 else {'shape':list(v.shape)}
            if isinstance(v,(list,tuple)):return [plain(x) for x in v]
            if isinstance(v,dict):return {str(k):plain(x) for k,x in v.items()}
            return v if isinstance(v,(str,int,float,bool,type(None))) else str(v)
        groups=[{k:plain(v) for k,v in g.items() if k!='params'}|{'parameter_entries':len(g['params'])} for g in state['param_groups']]
        steps=[]
        for v in state.get('state',{}).values():
            if 'step' in v:steps.append(float(v['step']))
        report['parent_optimizer_metadata'][label]=dict(groups=groups,state_entries=len(state.get('state',{})),step_min=min(steps,default=None),step_max=max(steps,default=None))
        del state
    write(output,report);compute_cleanup()

def readiness(output):
    import torch
    from nanochat import rl
    from nanochat.common import compute_init,compute_cleanup,get_base_dir
    from nanochat.checkpoint_manager import load_model_spec
    from nanochat.engine import Engine
    from nanochat.datapipe import fingerprints,read_manifest,exclude_signature
    from tasks.registry import build_task
    from nanochat.compute import generation_flops
    ddp,rank,local,world,device=compute_init('cuda')
    if world!=1:raise ValueError('Single GPU diagnostic only')
    base=Path(get_base_dir());spec=read(SPEC);entry=spec['rl_model']
    model,tok,meta=load_model_spec(str(base/entry['directory'])+':'+str(entry['step']),device,phase='eval');engine=Engine(model,tok)
    before=[p._version for p in model.parameters()]
    sources=['gsm8k','tinygsm','mbpp'];fps=fingerprints(sources,'rl')
    for s in sources:
        m=read_manifest(s,'rl')
        if m['spec']!=rl.PROBLEM_SOURCES[s] or m['decontamination'].get('exclude')!=exclude_signature(rl.excluded_problems(s)):
            raise ValueError('Fixed RL catalog/exclusion mismatch')
    tasks={s:build_task(s,kind='rl')[0] for s in sources}
    streams={d:rl.ProblemStream(d,tasks,seed=1234+i) for i,d in enumerate(['math','code'])}
    rows=[];rollout_flops=0.;token_count=0;raw=Path(output).with_suffix('.jsonl');raw.parent.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(max_workers=8) as pool,raw.open('x') as f:
        # Diagnostic quotas:32 math +64 code; native stream may skip uncheckable rows.
        for step,domain in enumerate(['math','code','math','code','code','code']):
            problems=streams[domain].take(rl.PROBLEMS_PER_STEP)
            prompts=[tok.render_for_completion(p['conversation']) for p in problems]
            with torch.inference_mode():
                greedy,_=engine.generate_multi(prompts,num_samples=1,max_tokens=rl.MAX_NEW_TOKENS,temperature=0.,top_k=rl.TOP_K,seeds=[rl.rollout_seed(p,step) for p in problems])
                completions,decode=engine.generate_multi(prompts,num_samples=rl.NUM_SAMPLES,max_tokens=rl.MAX_NEW_TOKENS,temperature=rl.TEMPERATURE,top_k=rl.TOP_K,seeds=[rl.rollout_seed(p,step) for p in problems])
            jobs=[(p,tok.decode(c)) for p,cs in zip(problems,completions) for c in cs]
            rewards=list(pool.map(lambda args:rl.reward(*args),jobs))
            grewards=list(pool.map(lambda args:rl.reward(*args),[(p,tok.decode(cs[0])) for p,cs in zip(problems,greedy)]))
            for i,(p,prompt,cs,n) in enumerate(zip(problems,prompts,completions,decode)):
                values=rewards[i*rl.NUM_SAMPLES:(i+1)*rl.NUM_SAMPLES];r=dict(id=p['id'],source=p['source'],domain=domain,step=step,prompt_tokens=len(prompt),greedy256_reward=grewards[i],**reward_group(values))
                rows.append(r);rollout_flops+=generation_flops(model,len(prompt),rl.NUM_SAMPLES,n)
                token_count+=sum(len(prompt)+len(c)+(len(c)<rl.MAX_NEW_TOKENS) for c in cs)
                f.write(json.dumps(dict(**r,rewards=values,completions=[tok.decode(c) for c in cs]))+'\n');f.flush()
            print('RL readiness block:',step,domain,'mixed groups',sum(r['mixed'] for r in rows),'problems',len(rows),flush=True)
    if before!=[p._version for p in model.parameters()]:raise ValueError('Unexpected policy parameter mutation')
    reports={}
    for source in sources:
        data=[r for r in rows if r['source']==source]
        reports[source]=dict(problems=len(data),sampled_answers=sum(r['samples'] for r in data),sample_reward_mean=sum(r['successes'] for r in data)/sum(r['samples'] for r in data),
            greedy256_solved=sum(r['greedy256_reward'] for r in data),any_correct_in16=sum(r['successes']>0 for r in data),
            mixed_reward_groups=sum(r['mixed'] for r in data),all_zero_groups=sum(r['all_zero'] for r in data),all_one_groups=sum(r['all_one'] for r in data),
            greedy_fail_with_sampled_success=sum(not r['greedy256_reward'] and r['successes']>0 for r in data),mean_advantage_variance=sum(r['advantage_variance'] for r in data)/len(data))
    write(output,dict(model=entry,sources=reports,problem_fingerprints=fps,
         sampling=dict(samples=rl.NUM_SAMPLES,max_new_tokens=rl.MAX_NEW_TOKENS,temperature=rl.TEMPERATURE,top_k=rl.TOP_K),
         native_equivalent_rollout_flops_observed=rollout_flops,native_equivalent_sampled_tokens=token_count,
         policy_gradient_flops=0,weight_updates=0,parent_train_flops=meta['compute_ledger']['train_flops'],
         limits='Read-only native-RL rollout/reward probe on fixed training problems, not an RL update or official validation score. Small predeclared source-balanced diagnostic sample; domain order differs from token-budget RL scheduling. No prompt, reward, sampler, exclusion or problem modification. Greedy uses256 cap to match RL, not official512. Any-correct@16 is an oracle diagnostic, not deployable scoring or proof RL can learn/generalize. Generated answers remain diagnostic artifacts, never SFT data. All-zero/all-one reward groups have zero group-relative advantages.'))
    compute_cleanup()

def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='cmd',required=True)
    a=s.add_parser('admit');a.add_argument('--run-dir',required=True)
    for name in ['matched','readiness']:
        a=s.add_parser(name);a.add_argument('--out',required=True)
        if name=='matched':a.add_argument('--spec',default=str(SPEC))
    a=p.parse_args()
    if a.cmd=='admit':admission(a.run_dir)
    elif a.cmd=='matched':matched(a.out,a.spec)
    else:readiness(a.out)

if __name__=='__main__':main()
