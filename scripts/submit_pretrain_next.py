"""Submit exactly two user-authorized pretraining studies with original baseline SFT."""
import datetime
import json
import os
from pathlib import Path
import subprocess
from scripts.experiments import ROOT,git

HOME=Path('/home/vagrawal/cs433-llm')
STUDY='20261201-vagrawal-pretrain-next-01'
SMOKE=STUDY+'-smoke-a01';PREP='20261201-vagrawal-basicfilter-01-prep-a01'
SMOKE_RECIPE='configs/experiments/20261201-vagrawal-pretrain-next-01-smoke.json'


def main():
    if os.environ.get('SLURM_JOB_ID'):raise RuntimeError('Submit from frontend')
    commit=git('rev-parse','HEAD')
    if git('status','--porcelain','--untracked-files=all'):raise RuntimeError('Dirty source checkout')
    checkouts={name:HOME/'checkouts'/f'{name}-01' for name in ['scale85','basicfilter']}
    for name,path in checkouts.items():
        if subprocess.check_output(['git','-C',str(path),'rev-parse','HEAD'],text=True).strip()!=commit or subprocess.check_output(['git','-C',str(path),'status','--porcelain'],text=True).strip():raise RuntimeError('Model checkout drift')
    for rid in [SMOKE,PREP]+[f'20261201-vagrawal-{n}-01-data-a01' for n in checkouts]:
        for root in [Path(os.environ['KUMA_RUN_ROOT'])/'attempts',Path(os.environ['KUMA_ARCHIVE_ROOT']),HOME/'telemetry',HOME/'records']:
            if (root/rid).exists():raise FileExistsError(rid)
    receipt=dict(study=STUDY,commit=commit,submitted_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),account='cs-433',partition='l40s',qos='academic',gpu_count_per_job=1,jobs={},plan='experiments/studies/pretrain_scale_filter_2026-12-01.md')
    path=HOME/'launches'/(STUDY+'.json')
    with path.open('x') as f:json.dump(receipt,f,indent=2)
    def submit(name,rid,checkout,script,extra,dependency=None):
        env=os.environ.copy();env.update(ATTEMPT_ID=rid,SMOKE_RUN_ID=SMOKE,SMOKE_RECIPE=SMOKE_RECIPE,PREP_ID=PREP,**extra)
        flags=[] if dependency is None else ['--dependency=afterok:'+dependency,'--kill-on-invalid-dep=yes']
        proc=subprocess.run(['sbatch','--parsable','--export=ALL','--chdir='+str(checkout),*flags,script],cwd=checkout,env=env,text=True,capture_output=True,check=True)
        ids=[l.split(';')[0] for l in proc.stdout.splitlines() if l.split(';')[0].isdigit()]
        if len(ids)!=1:raise RuntimeError('Unrecognized sbatch response')
        receipt['jobs'][name]=dict(id=ids[0],attempt_id=rid,checkout=str(checkout),script=script,dependency=dependency,environment=extra,stdout=proc.stdout,stderr=proc.stderr)
        tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(receipt,indent=2)+'\n');tmp.replace(path)
        print(name+': '+ids[0],flush=True);return ids[0]
    smoke=submit('smoke',SMOKE,ROOT,'runs/kuma/smoke.sbatch',{})
    prep=submit('filter-prepare',PREP,ROOT,'runs/kuma/pretrain_next_prepare.sbatch',{},smoke)
    submit('scale85','20261201-vagrawal-scale85-01-data-a01',checkouts['scale85'],'runs/kuma/pretrain_next_train.sbatch',{'DESIGN':'scale85'},smoke)
    submit('basicfilter','20261201-vagrawal-basicfilter-01-data-a01',checkouts['basicfilter'],'runs/kuma/pretrain_next_train.sbatch',{'DESIGN':'basicfilter'},prep)
    print(path)

if __name__=='__main__':main()
