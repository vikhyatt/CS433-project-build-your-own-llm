"""Read-only exact SFT/math-stream replay and matched native reward probes."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import json
import math
from pathlib import Path
from unittest.mock import patch

from scripts.experiments import ROOT, digest
from scripts.sft_forensics import read_conversations
from scripts.sft_scale_study import audit_packing, CoverageCounter
from scripts.sft_coverage_study import LIMITS, MIXTURE
from scripts.research_diagnostics import reward_group, conversation_rows

SPEC = ROOT / 'configs/studies/20261205-rl-collapse-v1.json'


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    path = Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x') as f:json.dump(value,f,indent=2,allow_nan=False);f.write('\n')


def exposure_class(mapping,key):
    return 'sft_seen' if mapping.get(key) is True else ('sft_unconsumed_train' if key in mapping else 'outside_sft_train')


def exposure(run_dir):
    from nanochat.common import get_base_dir
    from nanochat.tokenizer import get_tokenizer
    from nanochat.datapipe import doc_key
    from nanochat import rl
    from tasks.registry import build_task
    from scripts.analyze_rl_curves import parse
    base=Path(get_base_dir());run=Path(run_dir);spec=read(SPEC);tok=get_tokenizer()
    names={'gsm8k_full':'gsm8k','mbpp_full':'mbpp','tinygsm_full':'tinygsm'}
    used=defaultdict(set);original=CoverageCounter.observe
    def observe(self,name,row,step):
        original(self,name,row,step)
        if name in names:used[name].add(row)
    with patch.object(CoverageCounter,'observe',observe):
        proof=audit_packing(MIXTURE,tok,horizons=(768,),coverage_limits=LIMITS,source_shares=spec['source_shares'])
    expected=read(ROOT/'experiments/records'/spec['control']/'metrics/final_protocol_audit.json')['coverage']
    maps={};counts={}
    for source,rlname in names.items():
        if len(used[source])!=expected[source]['unique_rows']:raise ValueError('SFT consumption differs from original replay')
        maps[rlname]={doc_key(doc):i in used[source] for i,doc in enumerate(read_conversations(base/'data/sft'/source/'train.jsonl'))}
        counts[rlname]=dict(eligible=len(maps[rlname]),consumed=sum(maps[rlname].values()),unconsumed=sum(not v for v in maps[rlname].values()))
    target=run/'audit/exposure_keys.json.gz';target.parent.mkdir(parents=True,exist_ok=True)
    with gzip.open(target,'xt') as f:json.dump(maps,f,separators=(',',':'))
    task=build_task('gsm8k',kind='rl')[0];report={};prefixes={}
    for label in ['math50','hybrid50']:
        stream=rl.ProblemStream('math',{'gsm8k':task},seed=1234);seen_rl=set();rows=[];prefix=[]
        for row in parse((base/'logs'/label/'rl.log').read_text()):
            if row['domain']!='math':continue
            problems=stream.take(rl.PROBLEMS_PER_STEP);status=Counter();fresh=0;lengths=[]
            for p in problems:
                key=doc_key(p['conversation']);status[exposure_class(maps['gsm8k'],key)]+=1
                fresh+=p['id'] not in seen_rl;seen_rl.add(p['id']);prefix.append(p['id'])
                lengths.append(len(tok.render_for_completion(p['conversation'])))
            rows.append(dict(global_step=row['step'],math_update=len(rows)+1,reward=row['reward'],
                math_tokens=row['math_tokens'],counts=dict(status),new_to_rl=fresh,
                reader_epoch=stream.epochs['gsm8k'],mean_prompt_tokens=sum(lengths)/len(lengths)))
        report[label]=dict(rows=rows,total_unique_rl_problems=len(seen_rl),total_draws=len(prefix),final_reader_epoch=stream.epochs['gsm8k'])
        prefixes[label]=prefix
    shared=min(map(len,prefixes.values()))
    if prefixes['math50'][:shared]!=prefixes['hybrid50'][:shared]:raise ValueError('Math streams differ at matched math update')
    write(run/'metrics/exposure_replay.json',dict(sft_counts=counts,streams=report,common_math_prefix_problems=shared,
          exposure_file_sha256=digest(target),limits='Native deterministic SFT packing and native math sampler replay, no model updates. Exact canonical conversation identities, not row-index matching. Outside SFT train is not guaranteed absent from pretraining. No per-problem historical rewards reconstructed; native logs contain only batch means.'))


def probes(output,run_dir):
    import torch
    from nanochat.common import compute_init,compute_cleanup,get_base_dir
    from nanochat.checkpoint_manager import load_model_spec
    from nanochat.engine import Engine
    from nanochat.datapipe import doc_key
    from nanochat import rl
    from tasks.registry import build_task
    from tasks.mbpp import MBPP
    from tasks.eval_suite import extract_math_answer,extract_program,run_tests
    ddp,rank,local,world,device=compute_init('cuda')
    if world!=1:raise ValueError('One GPU diagnostics only')
    base=Path(get_base_dir());run=Path(run_dir);spec=read(SPEC)
    with gzip.open(run/'audit/exposure_keys.json.gz','rt') as f:maps=json.load(f)
    tasks={s:build_task(s,kind='rl') for s in ['gsm8k','tinygsm','mbpp']}
    # First fixed16 per prior-SFT-exposure class, shared across every saved model.
    math_groups=defaultdict(list)
    for i in range(len(tasks['gsm8k'][0])):
        doc=tasks['gsm8k'][0][i];kind=exposure_class(maps['gsm8k'],doc_key(doc))
        if kind not in ['sft_seen','sft_unconsumed_train'] or len(math_groups[kind])>=16:continue
        p=rl.make_problem('gsm8k',i,doc)
        if p is not None:math_groups[kind].append(p)
        if all(len(math_groups[k])==16 for k in ['sft_seen','sft_unconsumed_train']):break
    held=tasks['gsm8k'][1]
    if held is None:raise ValueError('Missing RL heldout source')
    math_groups['rl_heldout']=[rl.make_problem('gsm8k',i,held[i]) for i in range(16)]
    for p in math_groups['rl_heldout']:
        if p is None:raise ValueError('Uncheckable heldout probe')
        p['id']='heldout/'+p['id']
    if any(len(v)!=16 for v in math_groups.values()):raise ValueError('Missing math exposure class')
    stream=rl.ProblemStream('code',{s:tasks[s][0] for s in ['tinygsm','mbpp']},seed=1235)
    code_groups=defaultdict(list)
    while any(len(code_groups[s])<16 for s in ['tinygsm','mbpp']):
        for p in stream.take(16):
            if len(code_groups[p['source']])<16:code_groups[p['source']].append(p)
    mbpp=MBPP(splits=('train','prompt','validation'))
    full_tests={doc_key(mbpp.get_example(i)):'\n'.join(row['test_list']) for i,row in enumerate(mbpp.rows)}
    if any(doc_key(p['conversation']) not in full_tests for p in code_groups['mbpp']):raise ValueError('Training-only MBPP test identity mismatch')
    reference_checks={}
    for p in code_groups['mbpp']:
        key=doc_key(p['conversation']);code=extract_program(rl.message_text(p['conversation']['messages'][-1]['content']))
        reference_checks[key]=bool(run_tests({'imports':''},code,full_tests[key],timeout=rl.CODE_TIMEOUT))
    heldout_docs=[held[i] for i in range(min(64,len(held)))];report={};raw=Path(output).with_suffix('.jsonl');raw.parent.mkdir(parents=True,exist_ok=True)
    heldout_identity=None;prompt_identities={};baseline={}
    with raw.open('x') as f,ThreadPoolExecutor(max_workers=8) as pool:
        for label,entry in spec['models'].items():
            model,tok,meta=load_model_spec(str(base/entry['directory'])+':'+str(entry['step']),device,phase='eval')
            finite=all(bool(torch.isfinite(p).all()) for p in model.parameters())
            if not finite:report[label]=dict(weights_finite=False);del model;torch.cuda.empty_cache();continue
            if model.config.__dict__!=read(base/'models/control/meta_000768.json')['model_config']:raise ValueError('Probe architecture changed')
            if label=='control':baseline={n:p.detach().float().cpu() for n,p in model.named_parameters()}
            if not baseline:raise ValueError('Control must precede matched weight probes')
            norms=defaultdict(lambda:[0.,0.]);scalars={}
            for name,p in model.named_parameters():
                group='transformer' if name.startswith('transformer.h.') else ('value_embeds' if name.startswith('value_embeds.') else ('embedding' if name.startswith('transformer.wte.') else ('lm_head' if name.startswith('lm_head.') else 'scalars')))
                reference=baseline[name].to(device);delta=p.detach().float()-reference
                norms[group][0]+=float(delta.square().sum());norms[group][1]+=float(reference.square().sum())
                if p.numel()<=32:scalars[name]=p.detach().float().cpu().tolist()
                del reference,delta
            versions=[p._version for p in model.parameters()];engine=Engine(model,tok);groups=dict(math_groups)
            if label.startswith('h') or label=='control':groups.update(code_groups)
            model_report={}
            for group,problems in groups.items():
                prompts=[tok.render_for_completion(p['conversation']) for p in problems]
                identity=hashlib.sha256(json.dumps(prompts).encode()).hexdigest()
                if group in prompt_identities and prompt_identities[group]!=identity:raise ValueError('Matched sampling prompt drift')
                prompt_identities[group]=identity
                with torch.inference_mode():
                    completions,_=engine.generate_multi(prompts,num_samples=rl.NUM_SAMPLES,max_tokens=rl.MAX_NEW_TOKENS,
                        temperature=rl.TEMPERATURE,top_k=rl.TOP_K,seeds=[rl.rollout_seed(p,0) for p in problems])
                jobs=[(p,tok.decode(c)) for p,cs in zip(problems,completions) for c in cs]
                values=list(pool.map(lambda x:rl.reward(*x),jobs));full=None
                if group=='mbpp':
                    full=list(pool.map(lambda x:float(run_tests({'imports':''},extract_program(x[1]),full_tests[doc_key(x[0]['conversation'])],timeout=rl.CODE_TIMEOUT)) if reference_checks[doc_key(x[0]['conversation'])] else None,jobs))
                rows=[]
                for i,(p,cs) in enumerate(zip(problems,completions)):
                    rewards=values[i*16:(i+1)*16];row=dict(model=label,group=group,id=p['id'],problem_key=doc_key(p['conversation']),
                        sft_exposure=exposure_class(maps[p['source']],doc_key(p['conversation'])),**reward_group(rewards))
                    texts=[tok.decode(c) for c in cs];row.update(mean_completion_tokens=sum(map(len,cs))/16,
                        capped_samples=sum(len(c)>=256 for c in cs),no_number=sum(extract_math_answer(t) is None for t in texts),
                        calculator_samples=sum('<|python_start|>' in t for t in texts),unique_completions=len(set(texts)),
                        repeated_token_run_samples=sum(any(t.count(word)>30 for word in set(t.split()) if len(word)>1) for t in texts))
                    if full is not None:row['all_source_tests_successes']=int(sum(full[i*16:(i+1)*16])) if full[i*16] is not None else None
                    rows.append(row);f.write(json.dumps(dict(**row,rewards=rewards,all_source_test_rewards=None if full is None else full[i*16:(i+1)*16],completions=texts))+'\n');f.flush()
                model_report[group]=dict(problems=len(rows),prompt_sha256=identity,sample_reward_mean=sum(r['successes'] for r in rows)/(16*len(rows)),
                    mixed_groups=sum(r['mixed'] for r in rows),all_zero_groups=sum(r['all_zero'] for r in rows),all_one_groups=sum(r['all_one'] for r in rows),
                    cap_fraction=sum(r['capped_samples'] for r in rows)/(16*len(rows)),mean_completion_tokens=sum(r['mean_completion_tokens'] for r in rows)/len(rows),
                    mean_unique_completions=sum(r['unique_completions'] for r in rows)/len(rows),
                    no_number_fraction=sum(r['no_number'] for r in rows)/(16*len(rows)),calculator_fraction=sum(r['calculator_samples'] for r in rows)/(16*len(rows)),
                    repetition_fraction=sum(r['repeated_token_run_samples'] for r in rows)/(16*len(rows)))
                if full is not None:
                    checked=[r for r in rows if r['all_source_tests_successes'] is not None]
                    model_report[group]['all_source_tests_reference_checkable_problems']=len(checked)
                    model_report[group]['all_source_tests_reward_mean']=sum(r['all_source_tests_successes'] for r in checked)/(16*len(checked)) if checked else None
                print(label,group,json.dumps(model_report[group]),flush=True)
            losses=0.;targets=0;batchhash=hashlib.sha256()
            with torch.inference_mode():
                rows=[conversation_rows(d,tok) for d in heldout_docs]
                for i in range(0,len(rows),16):
                    batch=rows[i:i+16];x=torch.tensor([v[0] for v in batch],device=device,dtype=torch.int32);y=torch.tensor([v[1] for v in batch],device=device,dtype=torch.int64)
                    batchhash.update(x.cpu().numpy().tobytes());batchhash.update(y.cpu().numpy().tobytes())
                    loss=model(x,y,loss_reduction='none').view_as(y);valid=y>=0;losses+=float((loss*valid).sum());targets+=int(valid.sum())
            if versions!=[p._version for p in model.parameters()]:raise ValueError('Unexpected policy mutation')
            if heldout_identity is not None and batchhash.hexdigest()!=heldout_identity:raise ValueError('Heldout probe batch drift')
            heldout_identity=batchhash.hexdigest()
            report[label]=dict(step=entry['step'],weights_finite=True,groups=model_report,rl_heldout_assistant_nll=losses/targets,
                               heldout_batch_sha256=batchhash.hexdigest(),supervised_targets=targets,policy_updates=0,
                               relative_l2_from_control={g:math.sqrt(v[0]/v[1]) if v[1]>0 else None for g,v in norms.items()},scalar_parameters=scalars)
            del engine,model;torch.cuda.empty_cache()
    write(output,dict(models=report,limits='Read-only native T1/top50/16/max256 on same fixed catalog prompts/seeds across saved weights; not historical rollout reconstruction, not official validation score. Seen/unconsumed cohorts small and not difficulty-matched. Additional MBPP checks use all source-provided tests from allowed training splits only, never validation-suite tests; they do not alter native rewards. No generated SFT data, policy updates or protected-source changes.'))
    compute_cleanup()


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['exposure','probes']);p.add_argument('--run-dir',required=True);p.add_argument('--out');a=p.parse_args()
    if a.command=='exposure':exposure(a.run_dir)
    elif not a.out:p.error('--out required for probes')
    else:probes(a.out,a.run_dir)


if __name__=='__main__':main()
