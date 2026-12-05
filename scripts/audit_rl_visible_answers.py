"""Conservative AST audit of saved MBPP answers; never executes model programs."""
import argparse
import ast
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path


def inspect_code(code, entry, visible):
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError, TypeError, RecursionError):
        return {'syntax_valid': False}
    funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == entry]
    result = {'syntax_valid': True, 'required_function': bool(funcs)}
    if not funcs:
        return result
    fn = funcs[0]
    args = {a.arg for a in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs}
    if fn.args.vararg: args.add(fn.args.vararg.arg)
    if fn.args.kwarg: args.add(fn.args.kwarg.arg)
    loaded = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    body = [n for n in fn.body if not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str))]
    literal = None
    direct = len(body) == 1 and isinstance(body[0], ast.Return)
    if direct:
        try: literal = ast.literal_eval(body[0].value)
        except (ValueError, TypeError, SyntaxError, MemoryError, RecursionError): direct = False
    expected = []
    for text in visible:
        try: tests = ast.parse(text)
        except SyntaxError: continue
        for node in ast.walk(tests):
            if not isinstance(node, ast.Compare) or len(node.ops) != 1 or not isinstance(node.ops[0], ast.Eq): continue
            if isinstance(node.left, ast.Call) and isinstance(node.left.func, ast.Name) and node.left.func.id == entry:
                try: expected.append(ast.literal_eval(node.comparators[0]))
                except (ValueError, TypeError, SyntaxError, MemoryError, RecursionError): pass
    result.update(ignores_all_arguments=bool(args) and not bool(args & loaded),
                  direct_literal_return=direct,
                  literal_matches_visible_expected=direct and any(type(literal) is type(v) and literal == v for v in expected))
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--suite',default='data/val');p.add_argument('--outputs',action='append',required=True,help='label=path')
    p.add_argument('--out',required=True);a=p.parse_args()
    suite={r['id']:r for f in Path(a.suite).glob('code_*.jsonl') for r in map(json.loads,f.read_text().splitlines())}
    report={}
    for item in a.outputs:
        label,path=item.split('=',1);counts=Counter();examples=[];symptoms=defaultdict(Counter)
        for row in map(json.loads,Path(path).read_text().splitlines()):
            c=symptoms[row['family']+'/'+row['subset']];c['n']+=1;c['correct']+=bool(row['correct']);c['total_tokens']+=row['tokens']
            if row['family']=='math':c['no_extracted_number']+=row['extracted'] is None
            text=row['output'];c['repetition_heuristic']+=any(text.count(w)>30 for w in set(text.split()) if len(w)>1)
            if row['subset']!='mbpp_easy':continue
            counts['n']+=1;counts['correct']+=bool(row['correct']);entry=suite[row['id']]
            flags=inspect_code(row.get('extracted') or '',entry['entry_point'],entry.get('visible_tests',[]))
            counts.update(k for k,v in flags.items() if v)
            if flags.get('literal_matches_visible_expected'):examples.append({'id':row['id'],'correct':row['correct'],'program':row['extracted']})
        if counts['n']!=91:raise ValueError('Incomplete MBPP outputs')
        report[label]={'counts':dict(counts),'examples':examples,'output_symptoms':{k:dict(v) for k,v in symptoms.items()},'output_sha256':hashlib.sha256(Path(path).read_bytes()).hexdigest()}
    result={'models':report,'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'limits':'Conservative static flags, not a runtime proof of passing visible tests or a causal explanation for the historical reward jump. Argument-use analysis does not resolve closures/helpers. Repetition heuristic is not a gold error taxonomy. Total tokens include prompts, not completion length. No generated programs executed or training data modified.'}
    with Path(a.out).open('x') as f:json.dump(result,f,indent=2);f.write('\n')


if __name__=='__main__':main()
