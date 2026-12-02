"""Categorize original answers and optional faithful replay diagnostics without rescoring repairs."""
import argparse
import ast
from collections import Counter,defaultdict
import csv
import json
import math
from pathlib import Path
import re
from scripts.experiments import ROOT,digest
from tasks.eval_suite import load_suite,parse_number,extract_math_answer,math_answers_match


def numeric_operation(item):
    vals=[float(v) for v in re.findall(r'-?\d+(?:\.\d+)?',item['prompt'])]
    m=re.search(r'float\(_answer\)\s*-\s*\(([-+\d.eE]+)\)',item['test'])
    if len(vals)!=2 or not m:return 'other_or_more_than_two_numeric_literals'
    a,b=vals;target=float(m.group(1));ops={'addition':a+b,'subtract_first_second':a-b,'subtract_second_first':b-a,'multiplication':a*b}
    if b:ops['divide_first_second']=a/b
    if a:ops['divide_second_first']=b/a
    found=[k for k,v in ops.items() if math.isclose(v,target,rel_tol=1e-6,abs_tol=1e-6)]
    return found[0] if len(found)==1 else 'ambiguous_or_other'


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--webmath');p.add_argument('--webmathcode');p.add_argument('--models',help='JSON mapping label to run_id/outputs; default preserves old two-model CLI')
    p.add_argument('--diagnostics');p.add_argument('--out',required=True);a=p.parse_args()
    if not a.models and (not a.webmath or not a.webmathcode):p.error('Provide --models or both --webmath and --webmathcode')
    out=Path(a.out);out.mkdir(parents=True,exist_ok=False);suite={r['id']:r for r in load_suite('data/val')}
    diagnosis=Path(a.diagnostics) if a.diagnostics else None
    execution={}
    if diagnosis and (diagnosis/'code_failures.jsonl').exists():
        execution={(r['model'],r['id']):r for l in (diagnosis/'code_failures.jsonl').read_text().splitlines() if (r:=json.loads(l))}
    reports={};cases=[]
    specs=json.loads(Path(a.models).read_text()) if a.models else {label:dict(outputs=getattr(a,label),run_id=f'20261201-vagrawal-{label}-01-data-a02') for label in ('webmath','webmathcode')}
    for label,spec in specs.items():
        path=Path(spec['outputs']);rows=[json.loads(l) for l in path.read_text().splitlines()];rid=spec['run_id']
        assert len(rows)==len(suite)==638 and {r['id'] for r in rows}==set(suite), 'Incomplete or duplicate official outputs'
        idx=json.loads((ROOT/'experiments/records'/rid/'artifacts.json').read_text());assert digest(path)==idx['metrics/final_outputs.jsonl']['sha256']
        counters=defaultdict(Counter);groups=defaultdict(lambda:Counter(n=0,correct=0));raw_by={};replay={}
        if diagnosis and (diagnosis/(label+'_raw.jsonl')).exists():
            raw_by={r['id']:r for l in (diagnosis/(label+'_raw.jsonl')).read_text().splitlines() if (r:=json.loads(l))}
        if diagnosis and (diagnosis/(label+'_outputs.jsonl')).exists():
            replay={r['id']:r for l in (diagnosis/(label+'_outputs.jsonl')).read_text().splitlines() if (r:=json.loads(l))}
        for r in rows:
            item=suite[r['id']];s=r['subset'];c=counters[s];c['n']+=1;c['correct']+=r['correct']
            case=dict(model=label,id=r['id'],subset=s,original_correct=r['correct']);text=r['extracted'] or ''
            if r['family']=='math':
                pred=parse_number(text);ref=parse_number(item['answer'])
                c['no_parseable_answer']+=pred is None
                c['extracted_number_length_ge_100']+=len(text)>=100
                if not r['correct'] and pred is not None:
                    c['wrong_parseable_numeric_answer']+=1
                    nums=[parse_number(v) for v in re.findall(r'-?\d+(?:\.\d+)?',item['question'])]
                    c['incorrect_matches_question_numeric_literal']+=pred in nums
                if s=='arithmetic':
                    group=r['id'].split('/')[1].split('-')[0]
                    for g in ('arithmetic/'+group,'arithmetic/reference_'+('negative' if ref<0 else 'nonnegative')):
                        groups[g]['n']+=1;groups[g]['correct']+=r['correct']
                    case['difficulty_group']=group
                else:
                    n=len(re.findall(r'-?\d+(?:\.\d+)?',item['question']))
                    g='gsm8k/numeric_literal_count_'+('<=2' if n<=2 else '3' if n==3 else '>=4')
                    groups[g]['n']+=1;groups[g]['correct']+=r['correct']
            else:
                try:tree=ast.parse(text);c['syntax_valid']+=1
                except (SyntaxError,ValueError,TypeError) as err:
                    c['syntax_invalid']+=1;case['static_syntax_error']=str(err).split('(')[0]
                    tree=None
                lines=[v.strip() for v in text.splitlines() if len(v.strip())>=8]
                repeated=max(Counter(lines).values(),default=0)>=5
                long_identifier=max((len(v) for v in re.findall(r'[A-Za-z_]\w*',text)),default=0)>=80
                blank_block=bool(re.search(r'[ \t\n]{200,}',text))
                c['repeated_code_line_5plus_heuristic']+=repeated
                c['identifier_length_ge_80_heuristic']+=long_identifier
                c['whitespace_block_ge_200_heuristic']+=blank_block
                c['any_code_degeneration_heuristic']+=repeated or long_identifier or blank_block
                case['code_repetition_heuristic']=repeated or long_identifier or blank_block
                if tree:
                    fn=next((n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==item['entry_point']),None)
                    c['expected_top_level_function']+=fn is not None
                    if fn:
                        c['no_return_statement']+=not any(isinstance(n,ast.Return) for n in ast.walk(fn))
                        if s=='python_math':
                            req=len(fn.args.posonlyargs)+len(fn.args.args)-len(fn.args.defaults)+sum(v is None for v in fn.args.kw_defaults)
                            c['solution_requires_arguments']+=req>0
                if s=='python_math':
                    g='python_math/operator_proxy/'+numeric_operation(item);groups[g]['n']+=1;groups[g]['correct']+=r['correct']
                if s=='mbpp_easy':
                    t=ast.parse(item['test']);expanded=any(isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='inputs' for x in n.targets) and isinstance(n.value,(ast.List,ast.Tuple)) and len(n.value.elts)>3 for n in t.body)
                    g='mbpp/'+('expanded_input_harness' if expanded else 'other_test_harness');groups[g]['n']+=1;groups[g]['correct']+=r['correct']
                ex=execution.get((label,r['id']))
                if ex:
                    full=ex['full'];error=(full['error'] or 'pass').split(':')[0]
                    c['full_execution/'+error]+=1;c['execution_drift']+=not ex['reproduces_original']
                    case['execution_error']=error
                    if ex['visible'] is not None:
                        c['visible_test_pass']+=ex['visible']['success'];c['visible_pass_full_fail']+=ex['visible']['success'] and not full['success']
                        c['visible_test_count']+=1
            raw=raw_by.get(r['id'])
            if raw:
                rawtext=raw['raw_text'];c['raw_captured']+=1
                c['raw_stop/'+raw['inferred_stop_reason']]+=1
                case['raw_stop']=raw['inferred_stop_reason']
                if not r['correct']:c['original_failures_with_raw_token_limit']+=raw['inferred_stop_reason']=='token_limit'
                numloop=any(len(m.group(0))>=40 for m in re.finditer(r'(\d)\1+',rawtext))
                blankloop=any(len(m.group(0))>=100 for m in re.finditer(r'([ \t])\1+',rawtext))
                c['raw_long_digit_run_heuristic']+=numloop;c['raw_long_whitespace_run_heuristic']+=blankloop
                if r['family']=='math':
                    c['raw_hash_answer_marker']+='####' in rawtext
                    c['raw_calculator_open']+='<|python_start|>' in rawtext
                    c['raw_calculator_closed']+='<|python_end|>' in rawtext
                    c['raw_calculator_output']+='<|output_start|>' in rawtext
                    c['raw_no_extractable_number']+=extract_math_answer(rawtext) is None
                    c['raw_failure_with_hash_marker']+=(not replay.get(r['id'],r)['correct']) and '####' in rawtext
                    c['raw_correct_number_somewhere_but_failed']+=(not replay.get(r['id'],r)['correct']) and any(math_answers_match(v,item['answer']) for v in re.findall(r'-?\d+(?:\.\d+)?',rawtext))
                else:
                    c['raw_code_fence']+='```' in rawtext
                    c['raw_multiple_fenced_blocks']+=len(re.findall(r'```(?:python|py)?[^\n]*\n.*?```',rawtext,re.S))>1
            cases.append(case)
        reports[label]=dict(source_outputs_sha256=digest(path),subsets={s:dict(c) for s,c in counters.items()},difficulty_groups={g:dict(c,accuracy=c['correct']/c['n']) for g,c in sorted(groups.items())},raw_capture_count=len(raw_by),raw_replay_correctness_flips=sum(r['correct']!=replay[r['id']]['correct'] for r in rows if r['id'] in replay),
            limits='Syntax and parser properties are not semantic correctness. Numeric operator/prompt-length/test-harness strata are proxies, not gold difficulty. Raw repetition flags are heuristics. Number present somewhere is not proof of format-only failure. Raw analysis concerns faithful replay and reports drift.')
    result=dict(models=reports,code_execution_rows=len(execution),diagnostic_source=str(diagnosis) if diagnosis else None,
        state='full raw diagnostics available' if all(reports[l]['raw_capture_count']==638 for l in reports) else 'partial: raw diagnostics unavailable or incomplete')
    (out/'failure_summary.json').write_text(json.dumps(result,indent=2)+'\n')
    fields=sorted({k for row in cases for k in row})
    with (out/'case_annotations.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(cases)
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
