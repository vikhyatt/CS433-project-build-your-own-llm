"""Read-only CPU coverage audit of fixed catalog SFT pools; never execute code.

Syntax, length and import counts are descriptive proxies, not correctness labels.
The tokenizer and original conversations are unchanged. Raw examples stay out of
the aggregate report; no new data or selection policy is produced.
"""
import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

from scripts.experiments import tree_hash, digest
from scripts.sft_forensics import read_conversations


def require_full_catalog(manifest):
    """Reject capped or incompletely accounted SFT pools before scaling studies."""
    if manifest.get('kind') != 'sft' or int(manifest['spec'].get('max_docs', -1)) > 0:
        raise ValueError('Coverage-first requires an uncapped standard-pipeline SFT source')
    counts = manifest['counts']
    accounted = sum(counts[k] for k in ('empty', 'filtered', 'duplicates', 'contaminated', 'train', 'val'))
    if counts['raw'] != accounted or counts['train'] <= 0:
        raise ValueError('Full-catalog input accounting is incomplete')


def code_properties(text):
    blocks=re.findall(r'```(?:python|py)?\s*\n(.*?)```',text,re.S)
    code=blocks[0] if blocks else text
    try:
        tree=ast.parse(code)
    except (SyntaxError, ValueError, TypeError):
        return {'parseable':False,'fenced':bool(blocks)}
    imports=[];calls=[]
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):imports.extend(x.name.split('.')[0] for x in node.names)
        if isinstance(node,ast.ImportFrom):imports.append((node.module or '').split('.')[0])
        if isinstance(node,ast.Call):
            if isinstance(node.func,ast.Name):calls.append(node.func.id)
    funcs=[n for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]
    # Literal-normalized AST fingerprint is only a template-diversity proxy.
    class Normalize(ast.NodeTransformer):
        def visit_Constant(self,node):
            return ast.copy_location(ast.Constant(value=type(node.value).__name__),node)
    normalized=ast.dump(Normalize().visit(tree),include_attributes=False)
    return dict(parseable=True,fenced=bool(blocks),imports=imports,calls=calls,
                functions=len(funcs),ast_nodes=sum(1 for _ in ast.walk(tree)),
                nonempty_code_lines=sum(bool(line.strip()) for line in code.splitlines()),
                template_sha256=hashlib.sha256(normalized.encode()).hexdigest())


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True);p.add_argument('--sources',default='magicoder,mbpp,tinygsm_scale,gsm8k,metamathqa,smoltalk')
    p.add_argument('--require-full-catalog', action='store_true', help='Reject capped manifests and incomplete raw-row accounting')
    p.add_argument('--profile-only', action='store_true', help='Profile token coverage without the more expensive code AST proxies')
    a=p.parse_args()
    from nanochat.common import get_base_dir
    from nanochat.tokenizer import get_tokenizer
    base=Path(get_base_dir());tok=get_tokenizer();reports={}
    for name in a.sources.split(','):
        manifest=json.loads((base/'data/sft'/name/'manifest.json').read_text())
        if a.require_full_catalog: require_full_catalog(manifest)
        registry=manifest['spec']['registry']
        c=Counter();imports=Counter();calls=Counter();templates=Counter()
        for row in read_conversations(base/'data/sft'/name/'train.jsonl'):
            doc=row if 'messages' in row else dict(messages=[dict(role='user',content=row['question']),dict(role='assistant',content=row['answer'])])
            ids,mask=tok.render_conversation(doc,max_tokens=10**9)
            n=min(len(ids),1025);truncated=len(ids)>1025
            c['documents']+=1;c['retained_tokens']+=n;c['retained_supervised']+=sum(mask[1:1025]);c['full_supervised']+=sum(mask[1:])
            c['truncated_documents']+=truncated;c['zero_retained_supervised']+=not any(mask[1:1025])
            if truncated:
                c['retained_tokens_from_truncated']+=n;c['supervised_from_truncated']+=sum(mask[1:1025])
                partial=bool(mask[1024] and mask[1025])
                c['cut_inside_supervised_assistant_span']+=partial
                if partial:c['supervised_from_partial_assistant_conversations']+=sum(mask[1:1025])
            if not a.profile_only and registry in ['magicoder','mbpp','tinygsm']:
                text='\n'.join(m['content'] for m in doc['messages'] if m['role']=='assistant' and isinstance(m['content'],str))
                prop=code_properties(text);c['assistant_code_parseable']+=prop['parseable'];c['assistant_fenced_code']+=prop['fenced']
                if prop['parseable']:
                    c['code_has_function']+=prop['functions']>0;c['code_nonempty_lines_le_10']+=prop['nonempty_code_lines']<=10
                    c['code_ast_nodes_le_100']+=prop['ast_nodes']<=100
                    c['code_has_import']+=bool(prop['imports']);imports.update(prop['imports']);calls.update(prop['calls']);templates[prop['template_sha256']]+=1
            if c['documents']%25000==0:print(name,c['documents'],flush=True)
        assert c['documents']==manifest['counts']['train']
        reports[name]=dict(counts=dict(c),source_fingerprint=manifest['fingerprint'],
                           registry=registry,source_spec=manifest['spec'],pipeline_counts=manifest['counts'],
                           train_jsonl_sha256=digest(base/'data/sft'/name/'train.jsonl'),
                           val_jsonl_sha256=digest(base/'data/sft'/name/'val.jsonl') if (base/'data/sft'/name/'val.jsonl').exists() else None,
                           full_catalog_required=a.require_full_catalog,code_ast_profiled=not a.profile_only and registry in ['magicoder','mbpp','tinygsm'],
                           retained_token_fraction_from_truncated=c['retained_tokens_from_truncated']/c['retained_tokens'],
                           retained_supervised_fraction_from_truncated=c['supervised_from_truncated']/c['retained_supervised'],
                           import_counts=imports.most_common(20),call_counts=calls.most_common(20),
                           literal_normalized_ast_templates=len(templates),largest_template_count=max(templates.values(),default=0))
        print(name,json.dumps(reports[name]),flush=True)
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('x') as f:json.dump(dict(sources=reports,tokenizer_sha256=tree_hash(base/'tokenizer'),
        limits='Unique-source pool audit, not realized stream weights or loss attribution. Long conversations are not inherently low-quality; truncation is a different issue. AST extraction uses first fenced block or whole assistant text; failures can be prose/multiple blocks. Imports can be valid standard library. Template counts are a lexical/AST proxy, not semantic duplicates. No generated program was executed and no source text changed.'),f,indent=2);f.write('\n')


if __name__=='__main__':main()
