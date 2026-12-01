"""Submit exactly the authorized smoke -> six-source prep -> two SFT horizons."""
import datetime
import json
import os
from pathlib import Path
import subprocess
from scripts.experiments import ROOT, git

HOME=Path('/home/vagrawal/cs433-llm')
STUDY='20261201-vagrawal-sftscale-02'
SMOKE=STUDY+'-smoke-a01'; PREP=STUDY+'-prep-a01'
SMOKE_RECIPE='configs/experiments/20261201-vagrawal-sftscale-02-smoke.json'


def main():
    if os.environ.get('SLURM_JOB_ID'):raise RuntimeError('Submit from frontend')
    commit=git('rev-parse','HEAD')
    if git('status','--porcelain','--untracked-files=all'):raise RuntimeError('Dirty submit checkout')
    checkouts={s:HOME/'checkouts'/f'sftscale-{s}-02' for s in [384,768]}
    for s,path in checkouts.items():
        if subprocess.check_output(['git','-C',str(path),'rev-parse','HEAD'],text=True).strip()!=commit or subprocess.check_output(['git','-C',str(path),'status','--porcelain'],text=True).strip():raise RuntimeError('Model checkout drift')
    for rid in [SMOKE,PREP]+[f'20261201-vagrawal-sftscale-{s}-sft-a02' for s in checkouts]:
        for root in [Path(os.environ['KUMA_RUN_ROOT'])/'attempts',Path(os.environ['KUMA_ARCHIVE_ROOT']),HOME/'telemetry',HOME/'records']:
            if (root/rid).exists():raise FileExistsError(rid)
    path=HOME/'launches'/(STUDY+'.json')
    receipt=dict(study=STUDY,commit=commit,submitted_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),account='cs-433',partition='l40s',qos='academic',gpu_count_per_job=1,jobs={},plan='experiments/studies/sft_scaling_2026-12-01.md')
    with path.open('x') as f:json.dump(receipt,f,indent=2)
    def submit(name,rid,checkout,script,extra,dependency=None):
        env=os.environ.copy();env.update(ATTEMPT_ID=rid,SMOKE_RUN_ID=SMOKE,SMOKE_RECIPE=SMOKE_RECIPE,PREP_ID=PREP,**extra)
        dep=[] if dependency is None else ['--dependency=afterok:'+dependency,'--kill-on-invalid-dep=yes']
        proc=subprocess.run(['sbatch','--parsable','--export=ALL','--chdir='+str(checkout),*dep,script],cwd=checkout,env=env,text=True,capture_output=True,check=True)
        ids=[l.split(';')[0] for l in proc.stdout.splitlines() if l.split(';')[0].isdigit()]
        if len(ids)!=1:raise RuntimeError('Unrecognized submission response')
        receipt['jobs'][name]=dict(id=ids[0],attempt_id=rid,checkout=str(checkout),script=script,dependency=dependency,environment=extra,stdout=proc.stdout,stderr=proc.stderr)
        temp=path.with_suffix('.tmp');temp.write_text(json.dumps(receipt,indent=2)+'\n');temp.replace(path)
        print(name+': '+ids[0],flush=True);return ids[0]
    smoke=submit('smoke',SMOKE,ROOT,'runs/kuma/smoke.sbatch',{})
    prep=submit('prepare',PREP,ROOT,'runs/kuma/sft_scale_prepare_v2.sbatch',{},smoke)
    for s,checkout in checkouts.items():
        submit(str(s),f'20261201-vagrawal-sftscale-{s}-sft-a02',checkout,'runs/kuma/sft_scale_train.sbatch',{'STEPS':str(s)},prep)
    print(path)

if __name__=='__main__':main()
