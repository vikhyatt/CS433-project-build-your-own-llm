"""Re-execute saved programs through the original sandbox; retain failure diagnostics."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import re
from pathlib import Path


def parse_labels(value):
    labels=value.split(',')
    if len(set(labels))!=len(labels) or not labels or any(not re.fullmatch(r'[a-z0-9_]+', label) for label in labels):
        raise ValueError('Require unique simple model labels')
    return labels


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--references',required=True);p.add_argument('--out',required=True);p.add_argument('--labels',default='webmath,webmathcode');a=p.parse_args()
    from tasks.eval_suite import load_suite,build_program,CODE_TIMEOUT_SECONDS,CODE_MEMORY_BYTES
    from nanochat.execution import execute_code
    suite={r['id']:r for r in load_suite('data/val')};jobs=[]
    for label in parse_labels(a.labels):
        for line in (Path(a.references)/label/'final_outputs.jsonl').read_text().splitlines():
            r=json.loads(line)
            if r['family']=='code':jobs.append((label,r))
    def work(job):
        label,row=job;item=suite[row['id']]
        def run(tests):
            if not row['extracted'].strip():return dict(success=False,error='EmptyProgram',stderr='',stdout='',timeout=False,memory_exceeded=False)
            result=execute_code(build_program(item,row['extracted'],tests),timeout=CODE_TIMEOUT_SECONDS,maximum_memory_bytes=CODE_MEMORY_BYTES)
            return vars(result)
        full=run(item['test']);visible=run('\n'.join(item['visible_tests'])) if item['visible_tests'] else None
        return dict(model=label,id=row['id'],subset=row['subset'],original_correct=row['correct'],full=full,visible=visible,
            reproduces_original=bool(full['success'])==row['correct'])
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists():raise FileExistsError(out)
    counts={}
    with ThreadPoolExecutor(max_workers=8) as pool,out.open('x') as f:
        for i,r in enumerate(pool.map(work,jobs)):
            f.write(json.dumps(r)+'\n');f.flush()
            key=r['full']['error'] or 'pass';key=key.split(':')[0];counts[key]=counts.get(key,0)+1
            if i%100==0:print(f'Code diagnostics {i+1}/{len(jobs)}',flush=True)
    print(json.dumps(dict(count=len(jobs),error_categories=counts),indent=2))


if __name__=='__main__':main()
