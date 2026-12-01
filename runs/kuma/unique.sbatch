#!/bin/bash
#SBATCH --job-name=llm-fineweb8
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
python -m scripts.kuma_smoke --verify-run "$KUMA_RUN_ROOT/attempts/${PIPELINE_ID}-smoke-a01" --recipe "$SMOKE_RECIPE"
child=
stopping=0
stop() { stopping=1; if [ -n "$child" ]; then kill -TERM "$child" 2>/dev/null || true; fi; }
trap stop USR1 TERM INT
run_phase() {
    test "$stopping" = 0
    python -m scripts.kuma_run --recipe "$1" --id "$2" --output "$KUMA_RUN_ROOT/attempts" \
        --telemetry "$KUMA_HOME_ROOT/telemetry" --archive "$KUMA_ARCHIVE_ROOT" --archive-policy "$KUMA_ARCHIVE_POLICY" &
    child=$!
    if wait "$child"; then status=0; else status=$?; fi
    if [ "$stopping" != 0 ]; then wait "$child" 2>/dev/null || true; exit 130; fi
    child=
    return "$status"
}
PREP_ID="${PIPELINE_ID}-prep-a01"
run_phase "$RECIPE" "$PREP_ID"
TRAIN_RECIPE="configs/experiments/${PIPELINE_ID}-data.json"
python -m scripts.kuma_unique_recipe --prepared-run "$KUMA_RUN_ROOT/attempts/$PREP_ID" \
    --archive "$KUMA_ARCHIVE_ROOT/$PREP_ID" --out "$TRAIN_RECIPE"
# Only the generated input hashes change between recorders; smoke-tested code stays fixed.
git add -- "$TRAIN_RECIPE"
git -c commit.gpgsign=false commit -m "Pin eight-shard assets for $PIPELINE_ID"
python -m scripts.experiments plan --recipe "$TRAIN_RECIPE" --id "$ATTEMPT_ID" --output "$KUMA_RUN_ROOT/attempts" --nproc 1
run_phase "$TRAIN_RECIPE" "$ATTEMPT_ID"
python -m scripts.experiments export "$KUMA_ARCHIVE_ROOT/$PREP_ID" --uri "file://$KUMA_ARCHIVE_ROOT/$PREP_ID"
python -m scripts.collect_scale --archive "$KUMA_ARCHIVE_ROOT/$ATTEMPT_ID"
git add -- "experiments/records/$PREP_ID" "experiments/records/$ATTEMPT_ID" experiments/index.md experiments/people/data.md
git -c commit.gpgsign=false commit -m "Record $ATTEMPT_ID unique-data result awaiting review"
