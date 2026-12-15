"""Select three illustrative errors from indexed RL438 traces, without inference."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re

from tasks.eval_suite import math_answers_match

ROOT = Path(__file__).resolve().parents[2]
RECORD = ROOT / "experiments/records/20261213-vagrawal-pt25-01-diagnostic-a01"


def checked_rows(path, relative):
    data = path.read_bytes()
    expected = json.loads((RECORD / "artifacts.json").read_text())[relative]
    assert hashlib.sha256(data).hexdigest() == expected["sha256"]
    assert len(data) == expected["bytes"]
    rows = [json.loads(line) for line in data.splitlines()]
    assert len(rows) == 638 and len({r['id'] for r in rows}) == 638
    return {r['id']: r for r in rows}


def select(root):
    outputs = checked_rows(root / "metrics/f1_outputs.jsonl", "metrics/f1_outputs.jsonl")
    raw = checked_rows(root / "metrics/f1_raw.jsonl", "metrics/f1_raw.jsonl")
    problems = {}
    for name in ("math_val.jsonl", "code_val.jsonl"):
        for line in (ROOT / "data/val" / name).read_text().splitlines():
            row = json.loads(line)
            problems[row['id']] = row
    wrong = sorted((r for r in outputs.values() if not r['correct']), key=lambda r:r['id'])
    calls = re.compile(r'<\|python_start\|>(.*?)<\|python_end\|><\|output_start\|>(.*?)<\|output_end\|>', re.S)
    arithmetic = [r for r in wrong if r['subset'] == 'arithmetic']
    first_call = next(r for r in arithmetic if calls.search(raw[r['id']]['raw_text']))
    matching = next(r for r in arithmetic if any(
        math_answers_match(value.strip(), problems[r['id']]['answer'])
        for _,value in calls.findall(raw[r['id']]['raw_text'])))
    contract = None
    for r in wrong:
        if r['subset'] != 'mbpp_easy':
            continue
        try:
            tree = ast.parse(r['extracted'])
        except SyntaxError:
            continue
        if any(isinstance(n, ast.Return) and isinstance(n.value, ast.Call)
               and isinstance(n.value.func, ast.Name) and n.value.func.id == 'str'
               for n in ast.walk(tree)):
            contract = r
            break
    assert contract is not None
    examples = []
    for category,row in [('first_wrong_arithmetic_with_call',first_call),
                         ('first_wrong_arithmetic_with_matching_tool_result',matching),
                         ('first_parseable_wrong_mbpp_with_return_str',contract)]:
        problem = problems[row['id']]
        examples.append({'selection':category,'id':row['id'],'question':problem['question'],
            'reference_answer':problem.get('answer'),'visible_tests':problem.get('visible_tests'),
            'raw_generation':raw[row['id']]['raw_text'],'scored_output':row['output'],
            'extracted':row['extracted'],'correct':row['correct']})
    return {'checkpoint':'PT25 F1 RL438','source_record':str(RECORD.relative_to(ROOT)),
            'selection':'Lexicographically first failures meeting each descriptive rule; selected after evaluation.',
            'scope':'Illustrations only, not prevalence estimates, new evaluations or training data.',
            'examples':examples}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path, help='extracted original diagnostic archive')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.write_text(json.dumps(select(args.root),indent=2)+'\n')
