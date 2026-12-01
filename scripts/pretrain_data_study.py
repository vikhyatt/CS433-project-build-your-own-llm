"""Audit/basic-filter preparation and pin unchanged-training recipes for two data studies."""
import argparse
import bisect
import copy
import json
import math
from pathlib import Path

from scripts.experiments import ROOT, digest, load_recipe, tree_hash, verify

CONTROL = '20261201-vagrawal-webmathcode-01-data-a02'
PREP = '20261201-vagrawal-basicfilter-01-prep-a01'
SOURCE = 'fineweb_basic_v1'
TOK_HASH = 'a0ad5a347ebb10977544a8249fa345f9814c0048dc2f6a708f8d7eed60c696db'


def rows_from_lengths(batches, capacity=1025, buffer_size=1000):
    """Same best-fit/crop length decisions as the existing single-source loader.

    Source iteration/refill boundaries are preserved; sorted lengths replace
    repeated searches only in this CPU admission audit. Equal-length tie choices
    cannot change future length decisions. No training code uses this helper.
    """
    buffer = []
    while True:
        position = 0
        while position < capacity:
            while len(buffer) < buffer_size:
                batch = next(batches)
                for length in batch:
                    if length <= 0: raise ValueError('Non-positive tokenized document length')
                    bisect.insort(buffer, length)
            remaining = capacity - position
            index = bisect.bisect_right(buffer, remaining) - 1
            if index >= 0:
                position += buffer.pop(index)
            else:
                buffer.pop(0)
                position = capacity
        yield capacity - 1


def prepare_audit(output):
    from nanochat.common import get_base_dir
    from nanochat.tokenizer import get_tokenizer
    from nanochat.dataloader import _source_batches
    base=Path(get_base_dir())
    if tree_hash(base/'tokenizer') != TOK_HASH: raise ValueError('Fixed tokenizer differs')
    original=json.loads((base/'data/fineweb/manifest.json').read_text())
    filtered=json.loads((base/'data'/SOURCE/'manifest.json').read_text())
    expected=json.loads((ROOT/'configs/data/20261201-basicfilter-v1.json').read_text())['pretrain'][SOURCE]
    if filtered['spec']!=expected or len(filtered['inputs'])!=4:raise ValueError('Unexpected filtered source spec/inputs')
    if filtered['counts']['raw']!=original['counts']['raw']:raise ValueError('Filtered/unfiltered raw pools differ')
    rate=filtered['counts']['filtered']/filtered['counts']['raw']
    if rate < .001:raise ValueError('Filter changes <0.1% raw documents; stop this no-effect candidate before training')
    # Keep the original four-source SFT manifest identities, not the six-source study.
    ref=ROOT/'experiments/records'/CONTROL/'base/data'
    for name in ['fineweb','finemath','codeparrot','sft/gsm8k','sft/mbpp','sft/tinygsm','sft/smoltalk']:
        if json.loads((base/'data'/name/'manifest.json').read_text())['fingerprint']!=json.loads((ref/name/'manifest.json').read_text())['fingerprint']:
            raise ValueError('Control source changed: '+name)
    tokenizer=get_tokenizer();bos=tokenizer.get_bos_token_id();encoded=0;documents=0
    def lengths():
        nonlocal encoded,documents
        for texts,state in _source_batches(SOURCE,'train',None,128):
            if state['epoch']!=1:raise RuntimeError('Filtered source lacks first-pass capacity; refuse expensive training')
            ids=tokenizer.encode(texts,prepend=bos,num_threads=4)
            documents+=len(ids);encoded+=sum(map(len,ids))
            yield [len(row) for row in ids]
    # Control FineWeb consumes 1,550,694,400 positions; include a full global
    # batch of headroom for tokenizer buffering/prefetch and one-row rounding.
    required=1550694400+524288;rows=math.ceil(required/1024)
    stream=rows_from_lengths(lengths())
    for i in range(rows):
        next(stream)
        if (i+1)%250000==0:print('First-pass capacity audit rows:',i+1,flush=True)
    report=dict(source=SOURCE,filter_code_sha256=digest(ROOT/'filters/basic_web_v1.py'),
        original_fingerprint=original['fingerprint'],filtered_fingerprint=filtered['fingerprint'],
        counts=filtered['counts'],raw_document_rejection_fraction=rate,
        first_pass_verified_positions=rows*1024,required_training_positions=1550694400,
        encoded_tokens_in_capacity_audit=encoded,documents_encoded_in_capacity_audit=documents,
        tokenizer_sha256=TOK_HASH,data_flops=0,
        limitations='Admission audit only. Length-only reproduction of existing best-fit/crop decisions; not training/quality evidence. Source holdout changes after filtering, so native web bpb is not directly comparable. No near-dedup or text rewriting.')
    out=Path(output);out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('x') as f:json.dump(report,f,indent=2);f.write('\n')


def make_recipe(prepared,archive,out):
    prepared,archive=Path(prepared),Path(archive);verify(prepared);verify(archive)
    rec=json.loads((prepared/'run.json').read_text())
    if rec['id']!=PREP or rec['status']!='executed' or digest(prepared/'artifacts.json')!=digest(archive/'artifacts.json'):
        raise ValueError('Preparation not successfully sealed/archived')
    if rec['recipe']!=load_recipe(ROOT/'configs/experiments/20261201-vagrawal-basicfilter-01-prep.json'):
        raise ValueError('Preparation recipe mismatch')
    hashes=json.loads((prepared/'source_hashes.json').read_text())
    for name,h in hashes.items():
        if name.endswith('.py') or name=='uv.lock' or name.startswith('data/val/'):
            if digest(ROOT/name)!=h:raise ValueError('Executable/protected/input drift: '+name)
    audit=json.loads((prepared/'metrics/filter_admission.json').read_text())
    if audit['first_pass_verified_positions']<audit['required_training_positions']+524288:raise ValueError('Missing source-capacity gate')
    recipe=copy.deepcopy(load_recipe(ROOT/'configs/experiments/20261201-vagrawal-basicfilter-01-template.json'))
    recipe['inputs']=[dict(source=str(archive/'base'/name),destination=name,
        sha256=tree_hash(archive/'base'/name),producer_run=PREP,uri=archive.as_uri()) for name in ['data','tokenizer']]
    proof=archive/'metrics/filter_admission.json'
    recipe['inputs'].append(dict(source=str(proof),destination='audit/filter_admission.json',sha256=tree_hash(proof),producer_run=PREP,uri=archive.as_uri()))
    with Path(out).open('x') as f:json.dump(recipe,f,indent=2);f.write('\n')


def admission(run_dir, allocation):
    run=Path(run_dir);base=run/'base';alloc=json.loads(Path(allocation).read_text())
    recipe=json.loads((run/'recipe.json').read_text())
    args=next(s['args'] for s in recipe['stages'] if s['name']=='pretrain')
    opts=dict(a[2:].split('=',1) for a in args)
    if int(opts['num-iterations'])!=alloc['pretraining_steps'] or opts['batch-size']!='512' or opts['max-seq-len']!='1024':
        raise ValueError('Actual commands and allocation differ')
    if json.loads((ROOT/opts['mixture']).read_text())['sources']!=alloc['source_weights']:
        raise ValueError('Actual mixture differs from allocation')
    if tree_hash(base/'tokenizer')!=TOK_HASH:raise ValueError('Fixed tokenizer differs')
    ref=ROOT/'experiments/records'/CONTROL/'base/data'
    for name in ['fineweb','finemath','codeparrot','sft/gsm8k','sft/mbpp','sft/tinygsm','sft/smoltalk']:
        if json.loads((base/'data'/name/'manifest.json').read_text())['fingerprint']!=json.loads((ref/name/'manifest.json').read_text())['fingerprint']:
            raise ValueError('Original source changed: '+name)
    proofs={}
    for rid in [CONTROL,'20261201-vagrawal-webmath-01-data-a02']:
        parent=ROOT/'experiments/records'/rid
        for name in ['nanochat/dataloader.py','nanochat/compute_mixture.py','scripts/base_train.py']:
            if json.loads((parent/'source_hashes.json').read_text())[name]!=digest(ROOT/name):raise ValueError('Prior-capacity proof loader changed')
        step=5176 if rid==CONTROL else 5040
        meta=parent/'base/base_checkpoints'/rid/f'meta_{step:06d}.json'
        m=json.loads(meta.read_text())
        if any(v['epoch']!=1 for v in m['dataloader_state_dict']['sources'].values()):raise ValueError('Prior proof repeated a source')
        for name,tokens in m['source_tokens_consumed'].items():proofs[name]=max(proofs.get(name,0),tokens)
    total=alloc['pretraining_steps']*512*1024;norm=sum(alloc['source_weights'].values());targets={n:round(total*w/norm) for n,w in alloc['source_weights'].items()}
    for name,positions in targets.items():
        if name==SOURCE:
            audit=json.loads((base/'audit/filter_admission.json').read_text())
            if audit['filtered_fingerprint']!=json.loads((base/'data'/SOURCE/'manifest.json').read_text())['fingerprint'] or audit['filter_code_sha256']!=digest(ROOT/'filters/basic_web_v1.py'):
                raise ValueError('Filtered source proof mismatch')
            if audit['first_pass_verified_positions']<positions+32768:raise ValueError('Insufficient filtered first-pass proof')
        elif positions>proofs[name]+1024:raise ValueError('Target exceeds demonstrated first-pass prefix: '+name)
    (run/'metrics').mkdir(exist_ok=True)
    (run/'metrics/input_admission.json').write_text(json.dumps(dict(source_target_positions=targets,demonstrated_unfiltered_prefixes=proofs,
        original_sft_and_tokenizer_unchanged=True,limitations='Unfiltered capacity derives from sealed completed single-source packing prefixes; filtered FineWeb has independent length-packing admission.'),indent=2)+'\n')


def final_audit(run_dir,allocation):
    run=Path(run_dir);plan=json.loads(Path(allocation).read_text());steps=plan['pretraining_steps']
    meta=json.loads((run/'base/chatsft_checkpoints'/run.name/'meta_000085.json').read_text())
    from nanochat.compute import ledger_from_meta
    ledger=ledger_from_meta(meta)
    if meta['step']!=85 or not math.isclose(ledger['train_flops'],plan['total_flops'],rel_tol=1e-12):raise ValueError('Actual SFT horizon or cumulative FLOPs differs')
    recipe=json.loads((run/'recipe.json').read_text())
    sft=next(s for s in recipe['stages'] if s['module']=='scripts.chat_sft')
    control=load_recipe(ROOT/'experiments/records'/CONTROL/'recipe.json')
    prior=next(s for s in control['stages'] if s['module']=='scripts.chat_sft')
    normalized=lambda args:[a for a in args if not a.startswith('--model-step=')]
    if normalized(sft['args'])!=normalized(prior['args']):raise ValueError('Original SFT settings changed')
    result=json.loads((run/'metrics/final.json').read_text())
    if sum(v['n'] for v in result['summary']['subsets'].values())!=638:raise ValueError('Incomplete official evaluation')
    report=dict(parent_pretrain_step=steps,sft_step=85,selected_model_sha256=digest(run/'base/chatsft_checkpoints'/run.name/'model_000085.pt'),
                cumulative_training_flops=ledger['train_flops'],status='mechanical checks passed; independent scientific review pending')
    (run/'metrics/final_protocol_audit.json').write_text(json.dumps(report,indent=2)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    q=sub.add_parser('prepare-audit');q.add_argument('--output',required=True)
    q=sub.add_parser('recipe');q.add_argument('--prepared',required=True);q.add_argument('--archive',required=True);q.add_argument('--out',required=True)
    q=sub.add_parser('admission');q.add_argument('--run-dir',required=True);q.add_argument('--allocation',required=True)
    q=sub.add_parser('final-audit');q.add_argument('--run-dir',required=True);q.add_argument('--allocation',required=True)
    a=p.parse_args()
    if a.command=='prepare-audit':prepare_audit(a.output)
    elif a.command=='recipe':make_recipe(a.prepared,a.archive,a.out)
    elif a.command=='admission':admission(a.run_dir,a.allocation)
    else:final_audit(a.run_dir,a.allocation)

if __name__=='__main__':main()
