"""Read-only training-data audit. Never select, repair or generate training examples."""
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

from scripts.experiments import ROOT, digest, tree_hash
from scripts.sft_selection_study import read, write, row_hash
from scripts.sft_forensics import read_conversations
from scripts.sft_scale_study import TOK_HASH
from scripts.sft_followup_study import assert_native_sources


def code_block(response):
    blocks=re.findall(r'```(?:python|py)?\s*\n(.*?)```',response,re.S)
    return blocks[0] if blocks else response


def own_nodes(function):
    """Exclude nested function/class bodies from a function's local evidence."""
    def walk(node):
        yield node
        for child in ast.iter_child_nodes(node):
            if not isinstance(child,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef,ast.Lambda)):
                yield from walk(child)
    return list(walk(function))


def signature(node):
    a=node.args
    return dict(positional_only=[x.arg for x in a.posonlyargs],positional=[x.arg for x in a.args],
        keyword_only=[x.arg for x in a.kwonlyargs],vararg=a.vararg.arg if a.vararg else None,
        kwarg=a.kwarg.arg if a.kwarg else None,required_positional=len(a.posonlyargs)+len(a.args)-len(a.defaults),
        required_keyword_only=[x.arg for x,d in zip(a.kwonlyargs,a.kw_defaults) if d is None])


def inspect_contract(prompt,response):
    code=code_block(response)
    result=dict(parse_status='unknown',signature_status='unknown',functions=[],operations=[],
        source_asserts=[],dependencies=[],unresolved_names=[],trailing_code_fence_open=response.count('```')%2==1,
        limits='Static observations are not semantic correctness; absence of evidence remains unknown.')
    try: tree=ast.parse(code)
    except (SyntaxError,ValueError,TypeError,RecursionError): return result
    result['parse_status']='parsed'
    nodes=list(ast.walk(tree));functions=[]
    for f in nodes:
        if not isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef)):continue
        local=own_nodes(f); sig=signature(f)
        args=set(sig['positional_only']+sig['positional']+sig['keyword_only'])|{x for x in (sig['vararg'],sig['kwarg']) if x}
        used={n.id for n in local if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)}
        mutations=[]
        for n in local:
            if isinstance(n,(ast.Assign,ast.AnnAssign,ast.AugAssign,ast.Delete)):
                targets=n.targets if isinstance(n,(ast.Assign,ast.Delete)) else [n.target]
                for t in targets:
                    root=t
                    while isinstance(root,(ast.Subscript,ast.Attribute)):root=root.value
                    if isinstance(root,ast.Name) and root.id in args:
                        mutations.append(dict(argument=root.id,kind='rebinding' if isinstance(t,ast.Name) else 'direct_item_or_attribute_write'))
            if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id in args:
                if n.func.attr in {'append','extend','insert','pop','remove','clear','sort','reverse','update','setdefault','add','discard'}:
                    mutations.append(dict(argument=n.func.value.id,kind='possible_mutating_method',method=n.func.attr))
        functions.append(dict(name=f.name,signature=sig,used_arguments=sorted(args&used),
            unused_arguments=sorted(args-used),returns=[ast.dump(n.value,include_attributes=False) if n.value is not None else 'None' for n in local if isinstance(n,ast.Return)],
            yields=any(isinstance(n,(ast.Yield,ast.YieldFrom)) for n in local),mutation_observations=mutations,
            mutation_contract_status='unknown'))
    result['functions']=functions
    requested=[]
    for match in re.finditer(r'\b(?:async\s+)?def\s+(\w+)\s*\([^\n]*?\)\s*(?:->[^:\n]+)?\s*:',prompt):
        try: requested.append(ast.parse(match.group(0)+'\n pass').body[0])
        except SyntaxError: pass
    result['requested_explicit_signatures']=[dict(name=f.name,signature=signature(f)) for f in requested]
    if requested:
        statuses=[]
        for f in requested:
            candidates=[x for x in functions if x['name']==f.name]
            statuses.append('match' if len(candidates)==1 and candidates[0]['signature']==signature(f) else
                'mismatch' if len(candidates)==0 or len(candidates)==1 else 'unknown')
        result['signature_status']='mismatch' if 'mismatch' in statuses else 'unknown' if 'unknown' in statuses else 'match'
    names={n.id for n in nodes if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)}
    attrs={n.attr for n in nodes if isinstance(n,ast.Attribute)}
    calls={n.func.id for n in nodes if isinstance(n,ast.Call) and isinstance(n.func,ast.Name)}
    tags=set()
    if any(isinstance(n,ast.Subscript) for n in nodes):tags.add('indexing')
    if calls&{'sorted','min','max'} or attrs&{'sort','reverse'}:tags.add('ordering')
    if calls&{'len','Counter'} or attrs&{'count'}:tags.add('counting')
    if calls&{'filter'} or any(isinstance(n,ast.comprehension) and n.ifs for n in nodes):tags.add('filtering')
    if calls&{'sum','min','max','any','all'} or attrs&{'reduce'}:tags.add('aggregation')
    if calls&{'int','float','str','list','dict','tuple','set','bool','bytes'}:tags.add('type_conversion')
    result['operations']=sorted(tags)
    imports=[]
    for n in nodes:
        if isinstance(n,ast.Import): imports.extend(x.name.split('.')[0] for x in n.names)
        if isinstance(n,ast.ImportFrom):imports.append((n.module or '').split('.')[0])
    result['dependencies']=[dict(module=m,stdlib=m in sys.stdlib_module_names) for m in sorted(set(imports))]
    # Report potentially unresolved loads conservatively; lexical scoping/dynamic
    # imports and enclosing scopes can make them legitimate. Never reject on this.
    bound={n.id for n in nodes if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Store)}
    bound.update(n.arg for n in nodes if isinstance(n,ast.arg))
    bound.update(n.name for n in nodes if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)))
    for n in nodes:
        if isinstance(n,ast.Import):bound.update(x.asname or x.name.split('.')[0] for x in n.names)
        if isinstance(n,ast.ImportFrom):bound.update(x.asname or x.name for x in n.names)
    import builtins
    result['unresolved_names']=sorted(names-bound-set(dir(builtins)))
    result['source_asserts']=[ast.get_source_segment(code,n) for n in nodes if isinstance(n,ast.Assert)]
    return result


def audit(run_dir):
    from nanochat.common import get_base_dir
    from nanochat.tokenizer import get_tokenizer
    from tasks.mbpp import MBPP
    from nanochat.execution import execute_code
    from tasks.eval_suite import CODE_MEMORY_BYTES
    assert_native_sources();base=Path(get_base_dir());run=Path(run_dir);tok=get_tokenizer()
    if tree_hash(base/'tokenizer')!=TOK_HASH:raise ValueError('Tokenizer changed')
    expected=read(base/'audit/catalog_capacity.json')['sources']
    cache=base/'task_data/google-research-datasets--mbpp/full'
    for split in ('train','prompt','validation'):
        if not (cache/split/'manifest.json').is_file():raise ValueError('Missing permitted MBPP cache; refuse downloads')
    task=MBPP(splits=('train','prompt','validation'))
    raw={}
    for i,row in enumerate(task.rows):
        task_id=int(row['task_id'])
        if 11<=task_id<=510:raise ValueError('Forbidden MBPP test row')
        key=row_hash(task.get_example(i))
        if key in raw:raise ValueError('Ambiguous raw identity')
        raw[key]=row
    report={};rawfile=run/'metrics/python_contract_rows.jsonl';rawfile.parent.mkdir(parents=True,exist_ok=True)
    with rawfile.open('x') as out:
        for source in ('magicoder_full','mbpp_full'):
            path=base/'data/sft'/source/'train.jsonl'
            if digest(path)!=expected[source]['train_jsonl_sha256']:raise ValueError('Original training pool differs')
            counts=Counter();ops=Counter();examples=[]
            for i,doc in enumerate(read_conversations(path)):
                h=row_hash(doc);prompt='\n'.join(m['content'] for m in doc['messages'] if m['role']=='user' and isinstance(m['content'],str))
                response='\n'.join(m['content'] for m in doc['messages'] if m['role']=='assistant' and isinstance(m['content'],str))
                features=inspect_contract(prompt,response);ids,mask=tok.render_conversation(doc,max_tokens=10**9)
                test=dict(status='unknown',reason='No uniform source-provided executable test harness')
                if source=='mbpp_full':
                    if h not in raw:raise ValueError('Processed MBPP row does not match permitted source identity')
                    r=raw[h]; tests=r.get('test_list',[])
                    setup=r.get('test_setup_code','') or ''
                    if tests:
                        result=execute_code(setup+'\n'+code_block(response)+'\n'+'\n'.join(tests)+'\n',timeout=5.,maximum_memory_bytes=CODE_MEMORY_BYTES)
                        # Infrastructure/dependency errors are unknown, not false evidence of bad training labels.
                        if result.success: status='source_tests_pass'
                        elif result.timeout or result.memory_exceeded or 'No space left on device' in result.stderr or any(s in result.stderr for s in ('ImportError','ModuleNotFoundError','NameError')):status='unknown'
                        else:status='source_tests_fail'
                        test=dict(status=status,source_task_id=int(r['task_id']),n_tests=len(tests),timeout=result.timeout,memory_exceeded=result.memory_exceeded,error=result.error,stderr=result.stderr[-4000:])
                row=dict(source=source,row=i,hash=h,rendered_tokens=len(ids),retained_tokens=min(len(ids),1025),
                    full_context_fit=len(ids)<=1025,supervised_tokens=sum(mask[1:1025]),features=features,source_tests=test)
                counts['rows']+=1;counts['fits_context']+=row['full_context_fit'];counts['assistant_truncated']+=len(ids)>1025 and bool(mask[1025])
                counts['signature_'+features['signature_status']]+=1;counts['parse_'+features['parse_status']]+=1;counts[test['status']]+=1
                ops.update(features['operations']);out.write(json.dumps(row,ensure_ascii=False)+'\n')
                if test['status']=='source_tests_fail' and len(examples)<12:examples.append(dict(row=i,hash=h,test=test))
            if counts['rows']!=expected[source]['counts']['documents']:raise ValueError('Incomplete audit')
            report[source]=dict(counts=dict(counts),operation_rows=dict(ops),source_test_failure_examples=examples)
    write(run/'metrics/python_contract_audit.json',dict(sources=report,raw_sha256=digest(rawfile),
        policy_updates=0,selected_rows=0,selection_decision='DEFERRED: inspect audit and source examples before freezing one candidate. No automatic eligibility threshold or allowlist.',
        limits='Original training rows only, original heldouts never audited as training candidates. Source tests are finite evidence, not universal correctness. Mutation observations are direct syntax proxies, not alias analysis or an inferred desired mutation contract. Ambiguous prose/signatures, dynamic names, external dependencies and missing tests remain unknown and never automatically reject rows. No source text edits, target generation, validation-derived selection or policy training.'))
