#!/bin/bash
# Run once on Kuma. Each Slurm job receives an independent, immutable checkout.
set -euo pipefail
BUNDLE="${1:?Pass committed Git bundle}"
EXPECTED="${2:?Pass exact source commit}"
[[ "$EXPECTED" =~ ^[0-9a-f]{40}$ ]]
TASK_ROOT=/home/vagrawal/cs433-llm
BRANCH=experiments/f1-sft1109-rl-scale95-20261212
for KIND in smoke prep rebuild-pt transfer-sft transfer-rl scaled scaled-rl; do
    CHECKOUT="$TASK_ROOT/checkouts/f1-20261212-$KIND-a01"
    test ! -e "$CHECKOUT"
    git clone --quiet --branch "$BRANCH" "$BUNDLE" "$CHECKOUT"
    test "$(git -C "$CHECKOUT" rev-parse HEAD)" = "$EXPECTED"
    test -z "$(git -C "$CHECKOUT" status --porcelain --untracked-files=all)"
done
cd "$TASK_ROOT/checkouts/f1-20261212-smoke-a01"
git show "$EXPECTED:runs/kuma/submit_f1.sh" | cmp - "$0"
source runs/kuma/paths.sh
source "$UV_PROJECT_ENVIRONMENT/bin/activate"
PREFLIGHT="$TASK_ROOT/launches/20261212-f1-preflight.log"
python -m unittest discover -s tests -p test_f1_study.py > "$PREFLIGHT" 2>&1
python -m unittest discover -s tests -p test_experiments.py >> "$PREFLIGHT" 2>&1
python -m scripts.kuma_storage preflight --home-root "$KUMA_HOME_ROOT" --run-root "$KUMA_RUN_ROOT" --policy "$KUMA_ARCHIVE_POLICY" >> "$PREFLIGHT" 2>&1
python -m scripts.kuma_storage start-publisher --home-root "$KUMA_HOME_ROOT" >> "$PREFLIGHT" 2>&1
python - <<'PY'
import datetime,json,os,pathlib,subprocess
from scripts.experiments import load_recipe,commands
from scripts.f1_study import spec,producer
from scripts.plan_budget import cost
s=spec();home=pathlib.Path('/home/vagrawal/cs433-llm');scratch=pathlib.Path('/scratch/vagrawal/cs433-llm')
path=home/'launches/20261212-vagrawal-f1-01.json'
if path.exists():raise FileExistsError(path)
for kind in ('smoke','prep'):
    recipe=load_recipe(f'configs/experiments/20261212-vagrawal-f1-01-{kind}.json')
    for item in recipe['inputs']:
        producer(item['producer_run'])
        if not pathlib.Path(item['source']).exists():raise FileNotFoundError(item['source'])
    with (home/'launches/20261212-f1-preflight.log').open('a') as f:
        f.write(json.dumps(commands(recipe,s[kind+'_id'],scratch/'attempts'/s[kind+'_id'],1),indent=2)+'\n')
estimates={k:cost(json.loads(pathlib.Path(p).read_text()))['total'] for k,p in s['plans'].items()}
if any(v>=3e18 for v in estimates.values()):raise ValueError('Nominal lineage budget exceeded')
for rid in [s['smoke_id'],s['prep_id'],*s['ids'].values()]:
    for root in (scratch/'attempts',scratch/'archives',home/'telemetry'):
        if (root/rid).exists():raise FileExistsError(root/rid)
receipt=dict(submitted_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    source_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
    account='cs-433',partition='l40s',qos='academic',gpus_per_job=1,
    planned_cumulative_flops=estimates,jobs=[],review_status='awaiting execution and independent review')
with path.open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
dependencies={'smoke':None,'prep':'smoke','rebuild-pt':'prep','scaled':'prep',
              'transfer-sft':'rebuild-pt','transfer-rl':'transfer-sft','scaled-rl':'scaled'}
jobs={}
for kind in ('smoke','prep','rebuild-pt','scaled','transfer-sft','transfer-rl','scaled-rl'):
    rid=s[kind+'_id'] if kind in ('smoke','prep') else s['ids'][kind]
    checkout=home/'checkouts'/f'f1-20261212-{kind}-a01'
    env=os.environ.copy();env.update(KIND=kind,ATTEMPT_ID=rid)
    cmd=['sbatch','--parsable','--export=ALL','--account=cs-433','--partition=l40s','--qos=academic',
         '--job-name=llm-f1-'+kind,'--time='+('01:00:00' if kind=='smoke' else '12:00:00'),
         '--kill-on-invalid-dep=yes']
    if dependencies[kind]:cmd.append('--dependency=afterok:'+jobs[dependencies[kind]])
    cmd.append('runs/kuma/f1.sbatch')
    result=subprocess.run(cmd,cwd=checkout,env=env,capture_output=True,text=True,check=True)
    ids=[v.split(';')[0] for v in result.stdout.splitlines() if v.split(';')[0].isdigit()]
    if len(ids)!=1:raise RuntimeError('Cannot parse sbatch job ID: '+result.stdout)
    jobs[kind]=ids[0]
    receipt['jobs'].append(dict(kind=kind,job_id=ids[0],attempt_id=rid,checkout=str(checkout),dependency=dependencies[kind],command=cmd))
    path.write_text(json.dumps(receipt,indent=2)+'\n')
receipt['initial_queue']=subprocess.check_output(['squeue','-j',','.join(jobs.values()),'-o','%.12i %.28j %.12T %.10M %R'],text=True)
path.write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
PY
