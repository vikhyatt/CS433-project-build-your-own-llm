"""Whole-conversation SFT selection studies; no native trainer or source-text edits."""
import argparse
import ast
from collections import Counter, defaultdict, deque
import copy
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import re
import sys

from scripts.experiments import ROOT, digest, load_recipe, tree_hash, verify
from scripts.sft_followup_study import (ARCHIVES, CONTROL, PARENT, STEP_FLOPS,
    anchored_archive, assert_native_sources, checked_json, resolve_epochs, validate_packing)
from scripts.sft_coverage_study import LIMITS, indexed_input, check as check_execution
from scripts.sft_scale_study import TOK_HASH, audit_packing
from scripts.sft_forensics import read_conversations

SPEC = ROOT/'configs/studies/20261204-sft-selection-v1.json'


def read(path): return json.loads(Path(path).read_text())


def write(path, value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x') as f:json.dump(value,f,indent=2,allow_nan=False);f.write('\n')


def row_hash(document):
    return hashlib.sha256(json.dumps(document,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()


def _features(text):
    """Static proxies only. Never execute a program or treat parsing as correctness."""
    blocks=re.findall(r'```(?:python|py)?\s*\n(.*?)```',text,re.S)
    code=blocks[0] if blocks else text
    try: tree=ast.parse(code)
    except (SyntaxError,ValueError,TypeError,RecursionError):return dict(parseable=False)
    nodes=list(ast.walk(tree));imports=[]
    for n in nodes:
        if isinstance(n,ast.Import):imports.extend(a.name.split('.')[0] for a in n.names)
        if isinstance(n,ast.ImportFrom):imports.append((n.module or '').split('.')[0])
    funcs={n.name for n in nodes if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
    recursive=0
    for n in nodes:
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
            recursive+=sum(isinstance(c,ast.Call) and isinstance(c.func,ast.Name) and c.func.id==n.name for c in ast.walk(n))
    def depth(n,current=0):
        value=current+isinstance(n,(ast.For,ast.AsyncFor,ast.While,ast.If))
        return max([value]+[depth(c,value) for c in ast.iter_child_nodes(n)])
    tags=[]
    for label,types in [('strings',(ast.JoinedStr,)),('lists',(ast.List,ast.ListComp)),
                        ('dicts',(ast.Dict,ast.DictComp)),('indexing',(ast.Subscript,)),
                        ('conditionals',(ast.If,ast.IfExp)),('loops',(ast.For,ast.While,ast.comprehension))]:
        if any(isinstance(n,types) for n in nodes):tags.append(label)
    if any(isinstance(n,ast.Constant) and isinstance(n.value,str) for n in nodes):tags.append('strings')
    tags=sorted(set(tags))
    class Normalize(ast.NodeTransformer):
        def visit_Constant(self,node):
            return ast.copy_location(ast.Constant(value=type(node.value).__name__),node)
    template=hashlib.sha256(ast.dump(Normalize().visit(copy.deepcopy(tree)),include_attributes=False).encode()).hexdigest()
    return dict(parseable=True,template=template,tags=tags,functions=len(funcs),
                complexity=[sum(m not in sys.stdlib_module_names for m in imports),
                    sum(isinstance(n,ast.ClassDef) for n in nodes),recursive,depth(tree),len(nodes)])


def features(text):
    try:return _features(text)
    except RecursionError:return dict(parseable=False,reason='AST traversal depth')


def select_rows(rows,kind,fraction=.8):
    """Pure deterministic selection, token-mass threshold and unknown retention."""
    if kind not in ('diversity_code','moderate_code') or not 0<fraction<=1 or not rows:
        raise ValueError('Invalid selection request')
    if len({r['hash'] for r in rows})!=len(rows) or any(r['length']<=0 for r in rows):
        raise ValueError('Duplicate identities or invalid lengths')
    chosen={r['hash'] for r in rows if not r['features']['parseable']}
    mass=sum(r['length'] for r in rows if r['hash'] in chosen)
    target=math.ceil(sum(r['length'] for r in rows)*fraction)
    known=[r for r in rows if r['features']['parseable']]
    if kind=='moderate_code':
        ordered=iter(sorted(known,key=lambda r:(*r['features']['complexity'],r['response_length'],r['hash'])))
    else:
        groups=defaultdict(list)
        for r in known:groups[r['features']['template']].append(r)
        active=deque(deque(sorted(groups[k],key=lambda r:r['hash'])) for k in sorted(groups))
        def round_robin():
            while active:
                group=active.popleft();yield group.popleft()
                if group:active.append(group)
        ordered=round_robin()
    for r in ordered:
        if mass>=target:break
        chosen.add(r['hash']);mass+=r['length']
    if mass<target or not chosen or len(chosen)==len(rows):
        raise ValueError('Selection empty, insufficient or no-op; do not launch policy')
    return chosen


def describe(rows,chosen=None):
    rows=[r for r in rows if chosen is None or r['hash'] in chosen]
    templates=Counter(r['features']['template'] for r in rows if r['features']['parseable'])
    tags=Counter(tag for r in rows for tag in r['features'].get('tags',[]))
    known=sum(templates.values())
    return dict(rows=len(rows),retained_tokens=sum(r['length'] for r in rows),
                retained_supervised=sum(r['supervised'] for r in rows),
                parseable_rows=known,unknown_rows=len(rows)-known,
                template_count=len(templates),largest_template_count=max(templates.values(),default=0),
                template_hhi=sum((n/known)**2 for n in templates.values()) if known else None,
                feature_counts=dict(tags),complexity_sums=[sum(r['features']['complexity'][i] for r in rows if r['features']['parseable']) for i in range(5)])


@lru_cache(maxsize=2)
def allowlist(kind):
    from nanochat.common import get_base_dir
    return frozenset(read(Path(get_base_dir())/'selection'/f'{kind}.json')['hashes'])


def keep_diversity(document,record):return row_hash(document) in allowlist('diversity_code')


def keep_moderate(document,record):return row_hash(document) in allowlist('moderate_code')


def profile(output):
    from nanochat.common import get_base_dir
    from nanochat.tokenizer import get_tokenizer
    assert_native_sources();base=Path(get_base_dir());spec=read(SPEC)
    if tree_hash(base/'tokenizer')!=TOK_HASH:raise ValueError('Tokenizer drift')
    tok=get_tokenizer();source=base/'data/sft/magicoder_full'
    expected=read(base/'audit/catalog_capacity.json')['sources']['magicoder_full']
    if digest(source/'train.jsonl')!=expected['train_jsonl_sha256']:raise ValueError('Original pool drift')
    rows=[]
    for doc in read_conversations(source/'train.jsonl'):
        ids,mask=tok.render_conversation(doc,max_tokens=10**9)
        text='\n'.join(m['content'] for m in doc['messages'] if m['role']=='assistant' and isinstance(m['content'],str))
        rows.append(dict(hash=row_hash(doc),length=min(len(ids),1025),supervised=sum(mask[1:1025]),
                         response_length=sum(mask[1:]),features=features(text)))
    if len(rows)!=expected['counts']['documents'] or sum(r['length'] for r in rows)!=expected['counts']['retained_tokens']:
        raise ValueError('Original profile does not match frozen capacity')
    reports={'original':describe(rows)}
    for kind in ['diversity_code','moderate_code']:
        chosen=select_rows(rows,kind)
        write(base/'selection'/f'{kind}.json',dict(hashes=sorted(chosen),source_fingerprint=expected['source_fingerprint'],
              policy=spec['designs'][kind]['selection'],retained_token_fraction=.8))
        reports[kind]=describe(rows,chosen)
    reports['source_fingerprint']=expected['source_fingerprint']
    reports['stdlib_modules_sha256']=hashlib.sha256('\n'.join(sorted(sys.stdlib_module_names)).encode()).hexdigest()
    reports['python_version']=sys.version
    reports['limits']='Training rows only; immutable whole conversations. AST proxies are not semantics, correctness or gold difficulty. Unknown parsing/extraction retained. New pipeline holdouts can change. No source text, validation example, teacher or generated training text used.'
    write(output,reports)


def canonical_report(report,alias):
    report=copy.deepcopy(report)
    for key in ['per_source','occupied_position_shares','coverage']:
        if alias!='magicoder_full':report[key]['magicoder_full']=report[key].pop(alias)
    return report


def resolve(output):
    import numpy as np
    from nanochat.common import get_base_dir
    from nanochat.tokenizer import get_tokenizer
    from scripts.audit_sft_coverage import require_full_catalog
    base=Path(get_base_dir());spec=read(SPEC);tok=get_tokenizer();assert_native_sources()
    if tree_hash(base/'tokenizer')!=TOK_HASH:raise ValueError('Tokenizer drift')
    original=read(base/'audit/catalog_capacity.json')['sources']
    cache=base/'coverage/token_lengths.npz';frozen=read(ROOT/'experiments/records'/spec['length_cache_producer']/'artifacts.json')['base/coverage/token_lengths.npz']
    if digest(cache)!=frozen['sha256']:raise ValueError('Row-length cache drift')
    lengths={k:v.tolist() for k,v in np.load(cache).items()}
    for name in LIMITS:
        m=read(base/'data/sft'/name/'manifest.json');require_full_catalog(m)
        if m['fingerprint']!=original[name]['source_fingerprint'] or len(lengths[name])!=m['counts']['train'] or sum(lengths[name])!=original[name]['counts']['retained_tokens']:
            raise ValueError('Cached lengths/data identity mismatch')
    reference=read(base/'audit/coverage_allocation.json')['packing']['768']['totals']
    population=(reference['compute_positions']-reference['padding_positions'])*1.05
    bundle=dict(designs={},training_source_sha256=digest(ROOT/'scripts/chat_sft.py'),
                observer_source_sha256=digest(ROOT/'scripts/sft_scale_study.py'),selection_source_sha256=digest(Path(__file__)),
                tokenizer_sha256=TOK_HASH,profiles=read(base/'selection/profile.json'))
    for kind,design in spec['designs'].items():
        alias=design['source'];folder=base/'data/sft'/alias;m=read(folder/'manifest.json');require_full_catalog(m)
        expected_spec=read(ROOT/spec['data_config'])['sft'][alias] if kind!='complete_code' else original['magicoder_complete_full']['source_spec']
        if m['spec']!=expected_spec:raise ValueError('Selected pipeline source spec drift')
        values=[];seen=set();counts=dict(retained_supervised=0,truncated_rows=0,zero_target_rows=0)
        selected_ids=allowlist(kind) if kind!='complete_code' else None
        for doc in read_conversations(folder/'train.jsonl'):
            h=row_hash(doc)
            if h in seen or (selected_ids is not None and h not in selected_ids):raise ValueError('Selected row identity drift')
            seen.add(h);ids,mask=tok.render_conversation(doc,max_tokens=1026)
            values.append(min(len(ids),1025));counts['retained_supervised']+=sum(mask[1:1025]);counts['truncated_rows']+=len(ids)>1025;counts['zero_target_rows']+=not any(mask[1:1025])
        if len(values)!=m['counts']['train']:raise ValueError('Selected pool count mismatch')
        if kind=='complete_code' and (counts['truncated_rows'] or counts['zero_target_rows']):raise ValueError('Full-fit source incomplete')
        candidate=dict(lengths);candidate['magicoder_full']=values
        profiles=copy.deepcopy(original);profiles['magicoder_full']=dict(counts={'documents':len(values)})
        mixture,nominal=resolve_epochs(candidate,spec['target_occupied_shares'],population)
        mixture=mixture.replace('magicoder_full:',alias+':')
        targets={alias if s=='magicoder_full' else s:v for s,v in spec['target_occupied_shares'].items()}
        limits={alias if s=='magicoder_full' else s:v for s,v in LIMITS.items()}
        print('Admit:',kind,mixture,flush=True)
        packing=audit_packing(mixture,tok,horizons=(768,),source_shares=targets,coverage_limits=limits)
        normalized=canonical_report(packing['768'],alias)
        validate_packing(normalized,spec['target_occupied_shares'],768,profiles)
        packing['768']['coverage'][alias].update(normalized['coverage']['magicoder_full'])
        for s in LIMITS:
            if s!='magicoder_full':packing['768']['coverage'][s].update(normalized['coverage'][s])
        fps={s:read(base/'data/sft'/s/'manifest.json')['fingerprint'] for s in limits}
        bundle['designs'][kind]=dict(source=alias,steps=768,mixture=mixture,packing=packing,
            target_shares=targets,limits=limits,input_fingerprints=fps,source_profile=counts,
            selected_pool_rows=len(values),selected_pool_retained_tokens=sum(values),nominal=nominal)
    write(output,bundle)


def build_recipe(kind,archive):
    spec=read(SPEC);archive=Path(archive);bundle=checked_json(archive,'metrics/selection_allocation.json')
    d=bundle['designs'][kind];rec=copy.deepcopy(load_recipe(ROOT/'experiments/records'/CONTROL/'recipe.json'))
    rec.update(control=CONTROL,track='sft',hypothesis=spec['designs'][kind]['hypothesis'],
       changes=['Only Magicoder whole-conversation selection changes. Same original base5176 model/metadata/optimizer, all other source bytes, fixed occupied shares,768 steps, explicit native optimizer/LR flags and original official evaluation.',
       'Native finite source epochs are recalibrated to keep occupied shares after selection; global shuffled order, exact packed rows, supervised density and selected-source held-out split may change. No generated text, curriculum, RL or new pretraining.',
       'Fresh smoke, standard catalog pipeline, exact current-observer native packing, capacity/novelty/source-share admission, actual FLOPs, sealed artifacts and runtime audit are required.'],
       selection_rule='Predeclared final768; full638 official/default solver/oneGPU/batch256. All counts reported; independent review pending.',inputs=[])
    for source in d['limits']:
        rec['inputs'].append(indexed_input(archive,'base/data/sft/'+source))
    for rel,dest in [('base/tokenizer',None),('metrics/selection_allocation.json','audit/selection_allocation.json')]:
        rec['inputs'].append(indexed_input(archive,rel,dest))
    control=load_recipe(ROOT/'experiments/records'/CONTROL/'recipe.json')
    rec['inputs'] += [copy.deepcopy(i) for i in control['inputs'] if i['destination'].startswith('base_checkpoints/')]
    stages=[dict(name='input-admission',module='scripts.sft_selection_study',distributed=False,args=['admission','--kind='+kind,'--run-dir={run_dir}'])]
    for stage in rec['stages']:
        if stage['name']=='execution-audit':continue
        if stage['name'] in ('budget','budget-detail'):stage['args']=['--plan='+spec['plan']]
        if stage['name']=='sft':stage['args']=['--mixture='+d['mixture'] if a.startswith('--mixture=') else a for a in stage['args']]
        stages.append(stage)
    stages.append(dict(name='execution-audit',module='scripts.sft_selection_study',distributed=False,args=['check','--kind='+kind,'--run-dir={run_dir}']))
    rec['stages']=stages
    return rec


def recipe(kind,output):
    spec=read(SPEC);assert_native_sources();archive=ARCHIVES/spec['prep_id'];verify(archive)
    if read(archive/'run.json')['status']!='executed' or read(archive/'run.json')['recipe']!=load_recipe(ROOT/spec['prep_recipe']):
        raise ValueError('Exact preparation did not execute')
    for name,sha in read(archive/'source_hashes.json').items():
        if name.endswith('.py') or name=='uv.lock' or name.startswith('data/val/'):
            if digest(ROOT/name)!=sha:raise ValueError('Preparation executable drift: '+name)
    write(output,build_recipe(kind,archive))


def admission(kind,run_dir):
    spec=read(SPEC);run=Path(run_dir);base=run/'base';assert_native_sources()
    archive=ARCHIVES/spec['prep_id'];bundle=read(base/'audit/selection_allocation.json');d=bundle['designs'][kind]
    if read(run/'recipe.json')!=build_recipe(kind,archive):raise ValueError('Undeclared command/input change')
    if bundle!=checked_json(archive,'metrics/selection_allocation.json'):raise ValueError('Proof drift')
    for key,path in [('training_source_sha256','scripts/chat_sft.py'),('observer_source_sha256','scripts/sft_scale_study.py'),('selection_source_sha256','scripts/sft_selection_study.py')]:
        if bundle[key]!=digest(ROOT/path):raise ValueError('Current proof executable drift')
    if tree_hash(base/'tokenizer')!=TOK_HASH:raise ValueError('Fixed tokenizer mismatch')
    plan=read(ROOT/spec['plan']);reference=read(ROOT/'configs/plans/20261201-sftscale-768.json')
    if {k:v for k,v in plan.items() if k!='note'}!={k:v for k,v in reference.items() if k!='note'}:
        raise ValueError('Plan geometry/horizon differs from control')
    smoke=ARCHIVES/spec['smoke_id'];verify(smoke)
    if read(smoke/'run.json')['status']!='executed' or read(smoke/'run.json')['recipe']!=load_recipe(ROOT/spec['smoke_recipe']):
        raise ValueError('Fresh successful smoke missing')
    for name,sha in read(smoke/'source_hashes.json').items():
        if name.endswith('.py') or name=='uv.lock' or name.startswith('data/val/'):
            if digest(ROOT/name)!=sha:raise ValueError('Smoke executable drift')
    for s,fp in d['input_fingerprints'].items():
        manifest=read(base/'data/sft'/s/'manifest.json')
        if manifest['fingerprint']!=fp:raise ValueError('Source/ledger proof mismatch')
    parent=read(base/'base_checkpoints'/PARENT/'meta_005176.json')
    if parent['compute_ledger']['train_flops']!=5176*STEP_FLOPS:raise ValueError('Parent compute mismatch')
    write(run/'metrics/input_admission.json',dict(kind=kind,steps=768,parent=PARENT,
          cumulative_flops=(5176+768)*STEP_FLOPS,coverage=d['packing']['768']['coverage'],source_shares=d['packing']['768']['occupied_position_shares'],fresh_smoke=spec['smoke_id'],status='passed'))


def check(kind,run_dir):
    run=Path(run_dir);d=read(run/'base/audit/selection_allocation.json')['designs'][kind]
    check_execution(kind,run,design=(768,PARENT,5176,CONTROL),mixture=d['mixture'],proof=d,
                    source_aliases={'magicoder_full':d['source']})


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    for name in ['profile','resolve']:
        a=sub.add_parser(name);a.add_argument('--output',required=True)
    a=sub.add_parser('recipe');a.add_argument('--kind',choices=read(SPEC)['designs'],required=True);a.add_argument('--output',required=True)
    for name in ['admission','check']:
        a=sub.add_parser(name);a.add_argument('--kind',choices=read(SPEC)['designs'],required=True);a.add_argument('--run-dir',required=True)
    a=p.parse_args()
    if a.command=='profile':profile(a.output)
    elif a.command=='resolve':resolve(a.output)
    elif a.command=='recipe':recipe(a.kind,a.output)
    elif a.command=='admission':admission(a.kind,a.run_dir)
    else:check(a.kind,a.run_dir)


if __name__=='__main__':main()
