"""Submit the two explicitly authorized mixtures with shared, smoke-gated preparation.

Run from the committed prep checkout on Kuma's frontend. Model checkouts must
already exist at the same commit; this command never changes another checkout.
Every accepted sbatch ID is recorded immediately, including partial submissions.
"""
import datetime
import json
import os
from pathlib import Path
import subprocess
from scripts.experiments import ROOT, git

HOME=Path('/home/vagrawal/cs433-llm')
STUDY='20261201-vagrawal-parallel-mixtures-01'
PREP='20261201-vagrawal-mixprep-01-prep-a01'
SMOKE='20261201-vagrawal-mixprep-01-smoke-a01'
SMOKE_RECIPE='configs/experiments/kuma_compute_mix_smoke_v1.json'
MODELS=[('webmath','20261201-vagrawal-webmath-01-data-a01'),('webmathcode','20261201-vagrawal-webmathcode-01-data-a01')]


def main():
    if os.environ.get('SLURM_JOB_ID'):raise RuntimeError('Submit from the frontend')
    if git('status','--porcelain','--untracked-files=all'):raise RuntimeError('Dirty prep checkout')
    commit=git('rev-parse','HEAD')
    checkouts={name:HOME/'checkouts'/name for name,_ in MODELS}
    for name,path in checkouts.items():
        def check(*args):return subprocess.check_output(['git','-C',str(path),*args],text=True).strip()
        if check('rev-parse','HEAD')!=commit or check('status','--porcelain','--untracked-files=all'):
            raise RuntimeError('Model checkout must be clean at the smoke source commit: '+name)
    run_root=Path(os.environ['KUMA_RUN_ROOT']);archive_root=Path(os.environ['KUMA_ARCHIVE_ROOT'])
    for run_id in [SMOKE,PREP]+[rid for _,rid in MODELS]:
        for root in [run_root/'attempts',archive_root,HOME/'telemetry',HOME/'records']:
            if (root/run_id).exists():raise FileExistsError('Use fresh attempt IDs: '+run_id)
    path=HOME/'launches'/(STUDY+'.json');path.parent.mkdir(exist_ok=True)
    receipt=dict(study=STUDY,commit=commit,submitted_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),account='cs-433',partition='l40s',qos='academic',gpu_count_per_job=1,archive_root=str(archive_root),archive_policy=os.environ['KUMA_ARCHIVE_POLICY'],jobs={})
    with path.open('x') as f:json.dump(receipt,f,indent=2)
    def submit(name,run_id,checkout,script,extra_env,dependency=None):
        env=os.environ.copy();env.update(ATTEMPT_ID=run_id,SMOKE_RUN_ID=SMOKE,SMOKE_RECIPE=SMOKE_RECIPE,PREP_ID=PREP,**extra_env)
        flags=[] if dependency is None else ['--dependency=afterok:'+dependency,'--kill-on-invalid-dep=yes']
        proc=subprocess.run(['sbatch','--parsable','--export=ALL','--chdir='+str(checkout),*flags,script],cwd=checkout,env=env,text=True,capture_output=True,check=True)
        ids=[line.split(';')[0] for line in proc.stdout.splitlines() if line.split(';')[0].isdigit()]
        if len(ids)!=1:raise RuntimeError('Unrecognized sbatch response: '+proc.stdout)
        receipt['jobs'][name]=dict(id=ids[0],attempt_id=run_id,checkout=str(checkout),script=script,dependency=dependency,environment=extra_env,stdout=proc.stdout,stderr=proc.stderr)
        if name in checkouts:receipt['jobs'][name]['allocation']=json.loads((ROOT/extra_env['ALLOCATION']).read_text())
        temp=path.with_suffix('.tmp');temp.write_text(json.dumps(receipt,indent=2)+'\n');temp.replace(path)
        print(name+': '+ids[0],flush=True)
        return ids[0]
    smoke=submit('smoke',SMOKE,ROOT,'runs/kuma/smoke.sbatch',{})
    prep=submit('prepare',PREP,ROOT,'runs/kuma/mix_prepare.sbatch',{'RECIPE':'configs/experiments/20261201-vagrawal-mixprep-01.json'},smoke)
    for name,run_id in MODELS:
        submit(name,run_id,checkouts[name],'runs/kuma/mix_train.sbatch',{'ALLOCATION':f'configs/allocations/20261201-{name}-v1.json'},prep)
    print(str(path))


if __name__=='__main__':main()
