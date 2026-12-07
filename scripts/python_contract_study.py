"""Training-only static contract evidence; whole-conversation selection, never repair."""
import argparse
import ast
from collections import Counter, defaultdict
import math
from pathlib import Path
import re

from scripts.experiments import ROOT, digest, tree_hash
from scripts import sft_selection_study as selection
from scripts.sft_followup_study import assert_native_sources
from scripts.sft_scale_study import TOK_HASH
from scripts.sft_forensics import read_conversations
from scripts.mixture_sweep import fresh_smoke

SPEC = ROOT/'configs/studies/20261207-python-contract-v1.json'
read, write, row_hash = selection.read, selection.write, selection.row_hash


def contract_features(prompt, response):
    """AST evidence is deliberately weaker than semantic correctness.

    Unknown parses, prose-only contracts, unused arguments and constant returns
    are not classified as errors. No evaluation problems inform these features.
    """
    blocks = re.findall(r'```(?:python|py)?\s*\n(.*?)```', response, re.S)
    code = blocks[0] if blocks else response
    try:
        tree = ast.parse(code)
        funcs = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        evidence = 0; tags = set(); functions = []
        for f in funcs:
            args = {a.arg for a in f.args.posonlyargs+f.args.args+f.args.kwonlyargs}
            if f.args.vararg: args.add(f.args.vararg.arg)
            if f.args.kwarg: args.add(f.args.kwarg.arg)
            nodes = list(ast.walk(f))
            used = {n.id for n in nodes if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
            valued = any(isinstance(n, ast.Return) and n.value is not None for n in nodes)
            score = int(bool(args))+int(valued)+int(bool(args & used))
            functions.append(dict(name=f.name, arguments=sorted(args), used_arguments=sorted(args & used), valued_return=valued))
            evidence = max(evidence, score)
        for label, kinds in [('indexing',(ast.Subscript,)),('lists',(ast.List,ast.ListComp)),
                ('dictionaries',(ast.Dict,ast.DictComp)),('conditionals',(ast.If,ast.IfExp)),
                ('loops',(ast.For,ast.While,ast.comprehension)),('return',(ast.Return,))]:
            if any(isinstance(n,kinds) for n in ast.walk(tree)): tags.add(label)
        if any(isinstance(n,ast.Constant) and isinstance(n.value,str) for n in ast.walk(tree)): tags.add('strings')
        explicit_names = re.findall(r'\bdef\s+(\w+)\s*\(', prompt)
        name_match = bool(explicit_names) and all(n in {f.name for f in funcs} for n in explicit_names)
        return dict(parseable=True, score=evidence+int(name_match), strong=evidence==3,
            explicit_function_names=explicit_names, explicit_names_match=name_match if explicit_names else None,
            functions=functions, tags=sorted(tags))
    except (SyntaxError, ValueError, TypeError, RecursionError):
        return dict(parseable=False, score=0, strong=False, tags=[])


def choose(rows, fraction=.85):
    groups = defaultdict(list)
    for r in rows:
        groups[(r['stratum'], r['truncated'])].append(r)
    chosen = set()
    for group in groups.values():
        target = math.ceil(sum(r['length'] for r in group)*fraction); mass = 0
        for r in sorted(group, key=lambda r:(-r['features']['score'], r['hash'])):
            if mass >= target: break
            chosen.add(r['hash']); mass += r['length']
    if not chosen or len(chosen)==len(rows):
        raise ValueError('No selection effect')
    return chosen


def describe(rows):
    n=len(rows)
    return dict(rows=n, retained_tokens=sum(r['length'] for r in rows),
        parseable=sum(r['features']['parseable'] for r in rows),
        strong_function_evidence_fraction=sum(r['features']['strong'] for r in rows)/n,
        score_counts=dict(Counter(r['features']['score'] for r in rows)),
        tags=dict(Counter(t for r in rows for t in r['features']['tags'])),
        truncated_rows=sum(r['truncated'] for r in rows))


def profile(output):
    from nanochat.common import get_base_dir
    from nanochat.tokenizer import get_tokenizer
    fresh_smoke(); assert_native_sources(); base=Path(get_base_dir()); tok=get_tokenizer()
    if tree_hash(base/'tokenizer')!=TOK_HASH: raise ValueError('Tokenizer drift')
    reports={}; selected=None
    for source in ('magicoder_full','mbpp_full'):
        folder=base/'data/sft'/source
        expected=read(base/'audit/catalog_capacity.json')['sources'][source]
        if digest(folder/'train.jsonl')!=expected['train_jsonl_sha256']: raise ValueError('Training pool drift')
        rows=[]
        with (base/'selection'/f'{source}_contracts.jsonl').open('x') as out:
            import json
            for i,doc in enumerate(read_conversations(folder/'train.jsonl')):
                ids,mask=tok.render_conversation(doc,max_tokens=10**9)
                user='\n'.join(m['content'] for m in doc['messages'] if m['role']=='user' and isinstance(m['content'],str))
                response='\n'.join(m['content'] for m in doc['messages'] if m['role']=='assistant' and isinstance(m['content'],str))
                length=min(len(ids),1025)
                r=dict(hash=row_hash(doc), length=length, truncated=len(ids)>1025,
                    stratum=next(x for x in (128,256,512,1025) if length<=x), features=contract_features(user,response))
                rows.append(r); out.write(json.dumps(dict(row=i,**r))+'\n')
        if len(rows)!=expected['counts']['documents']: raise ValueError('Pool count drift')
        reports[source]=describe(rows)
        if source=='magicoder_full':
            selected=choose(rows); retained=[r for r in rows if r['hash'] in selected]
            reports['selected_magicoder']=describe(retained)
            gain=reports['selected_magicoder']['strong_function_evidence_fraction']-reports[source]['strong_function_evidence_fraction']
            reports['strong_evidence_gain']=gain
            # Freeze before outcomes. Do not weaken thresholds when a gate fails.
            if gain < .02: raise ValueError('Static evidence enrichment below predeclared 2pp; audit retained, no policy arm')
            write(base/'selection/contract.json',dict(hashes=sorted(selected),
                source_fingerprint=expected['source_fingerprint'], policy=read(SPEC)['designs']['contract']['selection']))
    reports['limitations']='Static parse/argument/return evidence only, not semantic correctness, true difficulty or gold test coverage. MBPP train rows only. No official evaluation rows, new text, generated targets, model ranking or repairs. Unknowns can be retained or excluded by the same frozen stratified ranking; they are never labeled wrong.'
    write(output,reports)


def keep_contract(document, record):
    return row_hash(document) in selection.allowlist('contract')


def configure():
    """Reuse the already tested generic selection/packing implementation.

    SPEC is process-local configuration, not a source edit or environment switch.
    Frozen old recipes continue to use their original spec in separate processes.
    """
    selection.SPEC=SPEC
    original=selection.build_recipe
    def build(kind, archive):
        r=original(kind,archive)
        for stage in r['stages']:
            if stage['module']=='scripts.sft_selection_study': stage['module']='scripts.python_contract_study'
        return r
    selection.build_recipe=build


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('command',choices=['audit','profile','resolve','recipe','admission','check'])
    p.add_argument('--kind',choices=['contract'],default='contract'); p.add_argument('--output'); p.add_argument('--run-dir'); a=p.parse_args()
    if a.command=='audit':
        from scripts.python_contract_audit import audit
        audit(a.run_dir); return
    if a.command=='profile':
        from nanochat.common import get_base_dir
        (Path(get_base_dir())/'selection').mkdir(parents=True,exist_ok=True)
        profile(a.output); return
    configure()
    if a.command=='resolve': selection.resolve(a.output)
    elif a.command=='recipe': selection.recipe(a.kind,a.output)
    elif a.command=='admission': selection.admission(a.kind,a.run_dir)
    else: selection.check(a.kind,a.run_dir)

if __name__=='__main__': main()
