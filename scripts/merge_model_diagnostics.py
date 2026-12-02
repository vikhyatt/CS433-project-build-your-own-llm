"""Hash-check and merge immutable diagnostic metrics; raw text stays outside Git.

A failed archive can contain successful diagnostic stages (the original audit
failed only in its later profiler). Preserve that status; require complete
per-model replay/outputs/alignment and291 saved-code outcomes, rather than
pretending every contributing archive was fully executed.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import shutil
from scripts.experiments import digest


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--archives',nargs='+',required=True);p.add_argument('--manifest',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    manifest=json.loads(Path(a.manifest).read_text());models=set(manifest['models']);out=Path(a.out);out.mkdir(parents=True,exist_ok=False);checked=[];codes=[]
    for value in a.archives:
        src=Path(value);idx=json.loads((src/'artifacts.json').read_text())
        for f in (src/'metrics').iterdir():
            if not f.is_file():continue
            key='metrics/'+f.name
            if digest(f)!=idx[key]['sha256']:raise ValueError('Metric hash mismatch: '+str(f))
            checked.append(dict(archive=str(src),name=key,sha256=idx[key]['sha256']))
            if f.name=='code_failures.jsonl':
                codes.extend(r for line in f.read_text().splitlines() if (r:=json.loads(line))['model'] in models)
            elif not f.name.startswith('inference_smoke'):
                if (out/f.name).exists():raise ValueError('Metric filename collision: '+f.name)
                shutil.copy2(f,out/f.name)
    if Counter(r['model'] for r in codes)!=Counter({m:291 for m in models}):raise ValueError('Incomplete/duplicate cohort code outcomes')
    if len({(r['model'],r['id']) for r in codes})!=len(codes):raise ValueError('Duplicate model/problem code outcomes')
    for label in models:
        for suffix in ['_raw.jsonl','_outputs.jsonl']:
            rows=[json.loads(l) for l in (out/(label+suffix)).read_text().splitlines()]
            if len(rows)!=638 or len({r['id'] for r in rows})!=638:raise ValueError('Incomplete full replay: '+label)
        if json.loads((out/(label+'_alignment.json')).read_text())['count']!=638:raise ValueError('Incomplete alignment')
    (out/'code_failures.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in codes))
    (out/'verification.json').write_text(json.dumps(checked,indent=2)+'\n')


if __name__=='__main__':main()
