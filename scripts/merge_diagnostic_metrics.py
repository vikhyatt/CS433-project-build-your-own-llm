"""Hash-check and merge new four-model metrics with the prior original-control replay.

The output contains raw generations: keep outside Git. This verifies downloaded
metric files, not checkpoint binaries or the complete remote archive.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import shutil
from scripts.experiments import digest


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--new-archive',required=True);p.add_argument('--old-archive',required=True);p.add_argument('--out',required=True);p.add_argument('--allow-partial',action='store_true');a=p.parse_args()
    new,old,out=Path(a.new_archive),Path(a.old_archive),Path(a.out)
    newrun=json.loads((new/'run.json').read_text())
    if newrun['status']!='executed' and not a.allow_partial:raise ValueError('New diagnostic run is not fully executed; inspect failure or explicitly allow partial evidence')
    out.mkdir(parents=True,exist_ok=False);checked=[]
    def check(root,path):
        index=json.loads((root/'artifacts.json').read_text());name=path.relative_to(root).as_posix()
        if digest(path)!=index[name]['sha256']:raise ValueError('Metric hash mismatch: '+name)
        checked.append(dict(archive=str(root),path=name,sha256=index[name]['sha256']))
    for path in (new/'metrics').glob('*'):
        if path.is_file():check(new,path);shutil.copy2(path,out/path.name)
    for name in ['webmathcode_raw.jsonl','webmathcode_outputs.jsonl','webmathcode_alignment.json']:
        path=old/'metrics'/name;check(old,path);shutil.copy2(path,out/name)
    path=old/'metrics/code_failures.jsonl';check(old,path)
    prior=[r for line in path.read_text().splitlines() if (r:=json.loads(line))['model']=='webmathcode']
    current=out/'code_failures.jsonl';rows=[json.loads(line) for line in current.read_text().splitlines()] if current.exists() else []
    if not a.allow_partial:
        assert Counter(r['model'] for r in rows)==Counter(dict(sft384=291,sft768=291,scale85=291,basicfilter=291))
        for label in ['sft384','sft768','scale85','basicfilter']:
            assert json.loads((out/(label+'_alignment.json')).read_text())['count']==638
    rows+=prior
    if len({(r['model'],r['id']) for r in rows})!=len(rows):raise ValueError('Duplicate code diagnostic IDs')
    current.write_text(''.join(json.dumps(r)+'\n' for r in rows))
    (out/'merged_input_verification.json').write_text(json.dumps(dict(new_execution_status=newrun['status'],allow_partial=a.allow_partial,checked=checked,code_rows=len(rows)),indent=2)+'\n')
    print(json.dumps(dict(metrics=str(out),new_status=newrun['status'],code_rows=len(rows))))

if __name__=='__main__':main()
