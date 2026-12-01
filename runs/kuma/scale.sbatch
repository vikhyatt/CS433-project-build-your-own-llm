#!/bin/bash
#SBATCH --job-name=llm-web2x
#SBATCH --account=cs-433
#SBATCH --partition=l40s
#SBATCH --qos=academic
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --time=08:00:00
#SBATCH --signal=B:USR1@900
#SBATCH --output=/home/vagrawal/cs433-llm/slurm/%x-%j.out
#SBATCH --error=/home/vagrawal/cs433-llm/slurm/%x-%j.err
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
: "${PIPELINE_ID:?}" "${ATTEMPT_ID:?}" "${RECIPE:?}"
source runs/kuma/paths.sh
source "$UV_PROJECT_ENVIRONMENT/bin/activate"
python -m scripts.kuma_smoke --verify-run "$KUMA_RUN_ROOT/attempts/${PIPELINE_ID}-smoke-a01" \
    --recipe "${SMOKE_RECIPE:-configs/experiments/kuma_flops_smoke_v2.json}"
python -m scripts.experiments plan --recipe "$RECIPE" --id "$ATTEMPT_ID" --output "$KUMA_RUN_ROOT/attempts" --nproc 1
child=
stop() { if [ -n "$child" ]; then kill -TERM "$child" 2>/dev/null || true; fi; }
trap stop USR1 TERM INT
python -m scripts.kuma_run --recipe "$RECIPE" --id "$ATTEMPT_ID" --output "$KUMA_RUN_ROOT/attempts" \
    --telemetry "$KUMA_HOME_ROOT/telemetry" --archive "$KUMA_ARCHIVE_ROOT" --archive-policy "$KUMA_ARCHIVE_POLICY" &
child=$!
if wait "$child"; then status=0; else status=$?; fi
wait "$child" 2>/dev/null || true
if [ "$status" != 0 ]; then exit "$status"; fi
python -m scripts.collect_scale --archive "$KUMA_ARCHIVE_ROOT/$ATTEMPT_ID"
git add -- "experiments/records/$ATTEMPT_ID" experiments/index.md experiments/people/data.md
git -c commit.gpgsign=false commit -m "Record $ATTEMPT_ID scale result awaiting review"
