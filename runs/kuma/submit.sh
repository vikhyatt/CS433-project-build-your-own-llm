#!/bin/bash
# Run on a Kuma frontend from this committed checkout; submits smoke + baseline.
set -euo pipefail
export PIPELINE_ID="${1:?Usage: bash runs/kuma/submit.sh UNIQUE_PIPELINE_ID}"
if [ -n "${SLURM_JOB_ID:-}" ]; then
    echo 'Submit from the Kuma frontend, outside an existing Slurm job.' >&2
    exit 1
fi
test -f AGENTS.md
test -z "$(git status --porcelain --untracked-files=all)"
source runs/kuma/paths.sh
source "$UV_PROJECT_ENVIRONMENT/bin/activate"
python -m scripts.kuma_storage preflight --home-root "$KUMA_HOME_ROOT" --run-root "$KUMA_RUN_ROOT"
python -m scripts.kuma_storage start-publisher --home-root "$KUMA_HOME_ROOT"
python - <<'PY'
import datetime, json, os, pathlib, subprocess
from scripts.experiments import SLUG
pipeline = os.environ['PIPELINE_ID']
if not SLUG.fullmatch(pipeline):
    raise ValueError('Invalid pipeline ID')
home = pathlib.Path(os.environ['KUMA_HOME_ROOT'])
scratch = pathlib.Path(os.environ['KUMA_RUN_ROOT'])
receipt_path = home / 'launches' / (pipeline + '.json')
receipt_path.parent.mkdir(exist_ok=True)
if receipt_path.exists():
    raise FileExistsError('This pipeline ID already has a launch receipt')
for phase in ('smoke','prep','baseline'):
    if (scratch/'attempts'/f'{pipeline}-{phase}-a01').exists() or (home/'telemetry'/f'{pipeline}-{phase}-a01').exists():
        raise FileExistsError('Attempt ID already exists; use a new pipeline ID')
env = os.environ.copy()
env['ATTEMPT_ID'] = pipeline + '-smoke-a01'
receipt = dict(pipeline_id=pipeline, commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
               submitted_at=datetime.datetime.now(datetime.timezone.utc).isoformat(), account='cs-433',partition='l40s',qos='academic',
               gpu_count=1, home_root=str(home),run_root=str(scratch),archive_root=str(home/'archives'),
               storage_profile='home-scratch-v1',quota_snapshot=os.environ['KUMA_QUOTA_SNAPSHOT'],jobs={})
def submit(name,args):
    result = subprocess.run(['sbatch','--parsable','--export=ALL',*args],env=env,text=True,capture_output=True,check=True)
    ids = [line.split(';')[0] for line in result.stdout.splitlines() if line.split(';')[0].isdigit()]
    if len(ids) != 1:
        raise RuntimeError('Cannot parse sbatch response: '+result.stdout)
    receipt['jobs'][name] = dict(id=ids[0],command=args,stdout=result.stdout,stderr=result.stderr)
    receipt_path.write_text(json.dumps(receipt,indent=2)+'\n')
    return ids[0]
smoke = submit('smoke',['runs/kuma/smoke.sbatch'])
baseline = submit('baseline',['--dependency=afterok:'+smoke,'--kill-on-invalid-dep=yes','runs/kuma/baseline.sbatch'])
print(json.dumps({'smoke':smoke,'baseline':baseline,'receipt':str(receipt_path)},indent=2))
PY
