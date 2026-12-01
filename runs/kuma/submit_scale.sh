#!/bin/bash
# Frontend submission: fresh smoke followed by the authorized 2x exposure study.
set -euo pipefail
export PIPELINE_ID="${1:?Usage: submit_scale.sh UNIQUE_PIPELINE_ID COMMITTED_RECIPE}"
export RECIPE="${2:?Set the committed scale recipe}"
test -z "${SLURM_JOB_ID:-}"
test -z "$(git status --porcelain --untracked-files=all)"
source runs/kuma/paths.sh
source "$UV_PROJECT_ENVIRONMENT/bin/activate"
export SMOKE_RECIPE="${SMOKE_RECIPE:-configs/experiments/kuma_flops_smoke_v2.json}"
export PIPELINE_SCRIPT="${3:-runs/kuma/scale.sbatch}"
python -m scripts.kuma_storage preflight --home-root "$KUMA_HOME_ROOT" --run-root "$KUMA_RUN_ROOT" --policy "$KUMA_ARCHIVE_POLICY"
python -m scripts.kuma_storage start-publisher --home-root "$KUMA_HOME_ROOT"
python - <<'PY'
import datetime,json,os,pathlib,subprocess
from scripts.experiments import SLUG,load_recipe
if os.environ['PIPELINE_SCRIPT'] not in {'runs/kuma/scale.sbatch','runs/kuma/unique.sbatch'}:raise ValueError('Unsupported pipeline script')
pipeline=os.environ['PIPELINE_ID'];recipe=load_recipe(os.environ['RECIPE'])
if not SLUG.fullmatch(pipeline) or recipe['track']!='data':raise ValueError('Expected unique data-track pipeline')
control=pathlib.Path('experiments/records')/recipe['control']
prior=json.loads((control/'metrics/final.json').read_text())
if prior['summary']['num_problems']!=638 or not prior['budget']['within_budget']:raise ValueError('Control is incomplete')
receipt_path=pathlib.Path(os.environ['KUMA_HOME_ROOT'])/'launches'/(pipeline+'.json')
receipt_path.parent.mkdir(exist_ok=True)
if receipt_path.exists():raise FileExistsError('Use a new pipeline ID')
for phase in ('smoke','prep','data'):
 run_id=f'{pipeline}-{phase}-a01'
 if any((pathlib.Path(root)/run_id).exists() for root in (os.environ['KUMA_RUN_ROOT']+'/attempts',os.environ['KUMA_HOME_ROOT']+'/telemetry',os.environ['KUMA_ARCHIVE_ROOT'])):raise FileExistsError('Attempt ID already exists')
receipt=dict(pipeline_id=pipeline,commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),submitted_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),account='cs-433',partition='l40s',qos='academic',gpu_count=1,recipe=os.environ['RECIPE'],control=recipe['control'],archive_policy=os.environ['KUMA_ARCHIVE_POLICY'],archive_root=os.environ['KUMA_ARCHIVE_ROOT'],durable_bulk_backup=os.environ['KUMA_ARCHIVE_POLICY']=='home',jobs={})
env=os.environ.copy()
def submit(name,script,extra=()):
 env['ATTEMPT_ID']=f'{pipeline}-'+('smoke' if name=='smoke' else 'data')+'-a01'
 response=subprocess.run(['sbatch','--parsable','--export=ALL',*extra,script],env=env,text=True,capture_output=True,check=True)
 ids=[l.split(';')[0] for l in response.stdout.splitlines() if l.split(';')[0].isdigit()]
 if len(ids)!=1:raise RuntimeError('Cannot parse sbatch job ID: '+response.stdout)
 receipt['jobs'][name]=dict(id=ids[0],script=script,arguments=list(extra),stdout=response.stdout,stderr=response.stderr)
 receipt_path.write_text(json.dumps(receipt,indent=2)+'\n')
 return ids[0]
smoke=submit('smoke','runs/kuma/smoke.sbatch')
scale=submit('scale',os.environ['PIPELINE_SCRIPT'],('--dependency=afterok:'+smoke,'--kill-on-invalid-dep=yes'))
print(json.dumps(dict(smoke=smoke,scale=scale,receipt=str(receipt_path)),indent=2))
PY
