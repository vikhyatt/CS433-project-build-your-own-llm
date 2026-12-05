#!/bin/bash
# Run on Kuma once with an immutable Git bundle and its exact commit.
set -euo pipefail
BUNDLE="${1:?Pass committed Git bundle}"
EXPECTED="${2:?Pass exact source commit}"
[[ "$EXPECTED" =~ ^[0-9a-f]{40}$ ]]
TASK_ROOT=/home/vagrawal/cs433-llm
for DESIGN in smoke math10 hybrid10 math50 hybrid50; do
 CHECKOUT="$TASK_ROOT/checkouts/native-rl-20261205-v2-$DESIGN"
 test ! -e "$CHECKOUT"
 git clone --quiet --branch experiments/native-rl-20261205 "$BUNDLE" "$CHECKOUT"
 test "$(git -C "$CHECKOUT" rev-parse HEAD)" = "$EXPECTED"
 test -z "$(git -C "$CHECKOUT" status --porcelain --untracked-files=all)"
done
cd "$TASK_ROOT/checkouts/native-rl-20261205-v2-smoke"
git show "$EXPECTED:runs/kuma/submit_native_rl.sh" | cmp - "$0"
source runs/kuma/paths.sh
source "$UV_PROJECT_ENVIRONMENT/bin/activate"
PREFLIGHT="$TASK_ROOT/launches/20261205-native-rl-v2-preflight.log"
python -m unittest discover -s tests -p test_rl_study.py > "$PREFLIGHT" 2>&1
python -m unittest discover -s tests -p test_experiments.py >> "$PREFLIGHT" 2>&1
python -m unittest discover -s tests -p test_research_diagnostics.py >> "$PREFLIGHT" 2>&1
python -m scripts.kuma_storage preflight --home-root "$KUMA_HOME_ROOT" --run-root "$KUMA_RUN_ROOT" --policy "$KUMA_ARCHIVE_POLICY" >> "$PREFLIGHT" 2>&1
python -m scripts.kuma_storage start-publisher --home-root "$KUMA_HOME_ROOT" >> "$PREFLIGHT" 2>&1
python - <<'PY'
import datetime,json,os,pathlib,subprocess
from scripts.experiments import load_recipe,commands
from scripts.rl_study import SPEC,plan_for
from scripts.plan_budget import cost
from scripts.sft_followup_study import anchored_archive
root=pathlib.Path('/home/vagrawal/cs433-llm');scratch=pathlib.Path('/scratch/vagrawal/cs433-llm')
spec=json.loads(SPEC.read_text());receipt_path=root/'launches/20261205-vagrawal-native-rl-01.json'
if receipt_path.exists():raise FileExistsError(receipt_path)
designs=['smoke']+list(spec['arms']);recipes={};estimates={}
for design in designs:
 recipe=spec['smoke_recipe'] if design=='smoke' else f'configs/experiments/20261205-vagrawal-rl-{design}-01.json'
 rid=spec['smoke_id'] if design=='smoke' else f'20261205-vagrawal-rl-{design}-01-integration-a01'
 for d in ['attempts','archives']:
  if (scratch/d/rid).exists():raise FileExistsError(rid)
 if (root/'telemetry'/rid).exists():raise FileExistsError(rid)
 r=load_recipe(recipe);recipes[design]=(recipe,rid)
 for producer in {i['producer_run'] for i in r['inputs']}:anchored_archive(producer)
 for item in r['inputs']:
  if not pathlib.Path(item['source']).exists():raise FileNotFoundError(item['source'])
 expanded=commands(r,rid,scratch/'attempts'/rid,1)
 with (root/'launches/20261205-native-rl-v2-preflight.log').open('a') as log:log.write(json.dumps({'design':design,'expanded':expanded},indent=2)+'\n')
 if design!='smoke':
  estimate=cost(plan_for(spec,design))['total']
  if estimate>=3e18:raise ValueError('Cumulative budget exceeded')
  estimates[design]=estimate
v=os.statvfs(scratch)
if v.f_bavail*v.f_frsize<200*2**30 or v.f_favail<10000:raise RuntimeError('Insufficient shared scratch space')
probe=root/'launches/.native-rl-fsync'
with probe.open('xb') as f:f.write(b'preflight\n');f.flush();os.fsync(f.fileno())
probe.unlink()
receipt=dict(submitted_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),source_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),account='cs-433',partition='l40s',qos='academic',gpus_per_job=1,cpus_per_job=8,tests='7 RL study +9 recorder +9 research checks passed',planned_cumulative_flops=estimates,parent=spec['parent'],parent_step=768,token_interpretation=spec['budget_interpretation'],preflight_log=str(root/'launches/20261205-native-rl-v2-preflight.log'),free_scratch_bytes=v.f_bavail*v.f_frsize,jobs=[])
def persist():receipt_path.write_text(json.dumps(receipt,indent=2)+'\n')
with receipt_path.open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
smoke_id=None
for design in designs:
 recipe,rid=recipes[design];checkout=root/'checkouts'/('native-rl-20261205-v2-'+design)
 env=os.environ.copy();env.update(ATTEMPT_ID=rid,RECIPE=recipe)
 cmd=['sbatch','--parsable','--export=ALL','--account=cs-433','--partition=l40s','--qos=academic','--job-name=llm-rl-'+design,'--time='+('00:45:00' if design=='smoke' else '06:00:00')]
 if smoke_id:cmd.append('--dependency=afterok:'+smoke_id)
 cmd.append('runs/kuma/train.sbatch')
 result=subprocess.run(cmd,cwd=checkout,env=env,capture_output=True,text=True,check=True)
 ids=[l.split(';')[0] for l in result.stdout.splitlines() if l.split(';')[0].isdigit()]
 if len(ids)!=1:raise RuntimeError('Unexpected sbatch output:'+result.stdout)
 if design=='smoke':smoke_id=ids[0]
 receipt['jobs'].append(dict(design=design,job_id=ids[0],attempt_id=rid,recipe=recipe,checkout=str(checkout),command=cmd));persist()
receipt['initial_queue']=subprocess.check_output(['squeue','-j',','.join(j['job_id'] for j in receipt['jobs']),'-o','%.12i %.24j %.12T %.10M %R'],text=True);persist()
print(json.dumps(receipt,indent=2))
PY
