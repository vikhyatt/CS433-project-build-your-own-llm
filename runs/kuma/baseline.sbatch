#!/bin/bash
#SBATCH --job-name=llm-baseline-pipeline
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
: "${PIPELINE_ID:?Set a unique PIPELINE_ID}"
cd "${SLURM_SUBMIT_DIR:?}"
source runs/kuma/paths.sh
source "$UV_PROJECT_ENVIRONMENT/bin/activate"
python -m scripts.kuma_storage preflight --home-root "$KUMA_HOME_ROOT" --run-root "$KUMA_RUN_ROOT" --policy "$KUMA_ARCHIVE_POLICY"
# Forward Slurm's advance warning to the active wrapper; it stops/seals the recorder.
child=
stopping=0
stop() { stopping=1; if [ -n "$child" ]; then kill -TERM "$child" 2>/dev/null || true; fi; }
trap stop USR1 TERM INT
run_phase() {
    test "$stopping" = 0
    python -m scripts.kuma_run --recipe "$1" --id "$2" \
        --output "$KUMA_RUN_ROOT/attempts" --telemetry "$KUMA_HOME_ROOT/telemetry" \
        --archive "$KUMA_ARCHIVE_ROOT" --archive-policy "$KUMA_ARCHIVE_POLICY" &
    child=$!
    # Bash wait may be interrupted by the trap; allow the recorder to finish sealing.
    if wait "$child"; then phase_code=0; else phase_code=$?; fi
    if [ "$stopping" != 0 ]; then wait "$child" 2>/dev/null || true; exit 130; fi
    child=
    return "$phase_code"
}
SMOKE_RUN="$KUMA_RUN_ROOT/attempts/${PIPELINE_ID}-smoke-a01"
if [ -e "$SMOKE_RUN" ]; then
    python -m scripts.kuma_smoke --verify-run "$SMOKE_RUN" --recipe "${SMOKE_RECIPE:-configs/experiments/kuma_smoke_v1.json}"
else
    run_phase "${SMOKE_RECIPE:-configs/experiments/kuma_smoke_v1.json}" "${PIPELINE_ID}-smoke-a01"
fi
if [ -n "${PREPARED_RECIPE:-}" ]; then
    RECIPE="$PREPARED_RECIPE"
    : "${PREPARED_RUN_ID:?Identify the reused preparation attempt}"
else
    PREPARED_RUN_ID="${PIPELINE_ID}-prep-a01"
    run_phase configs/experiments/kuma_prepare_baseline_v1.json "${PIPELINE_ID}-prep-a01"
    RECIPE="configs/experiments/${PIPELINE_ID}-baseline.json"
    python -m scripts.kuma_recipe --prepared-run "$KUMA_RUN_ROOT/attempts/${PIPELINE_ID}-prep-a01" \
        --prepared-archive "$KUMA_ARCHIVE_ROOT/${PIPELINE_ID}-prep-a01" --out "$RECIPE"
    # No recorder is active here. Pin the generated hashes in a new source commit.
    git add -- "$RECIPE"
    git -c commit.gpgsign=false commit -m "Pin prepared assets for ${PIPELINE_ID} baseline"
fi
python -m scripts.experiments plan --recipe "$RECIPE" --id "${PIPELINE_ID}-baseline-a01" \
    --output "$KUMA_RUN_ROOT/attempts" --nproc 1
run_phase "$RECIPE" "${PIPELINE_ID}-baseline-a01"
python -m scripts.kuma_collect --pipeline-id "$PIPELINE_ID" --output-root "$KUMA_RUN_ROOT/attempts" \
    --archive-root "$KUMA_ARCHIVE_ROOT" --prepared-run-id "$PREPARED_RUN_ID"
git add -- "experiments/records/${PIPELINE_ID}-smoke-a01" "experiments/records/${PREPARED_RUN_ID}" \
    "experiments/records/${PIPELINE_ID}-baseline-a01" experiments/index.md experiments/people/data.md experiments/baseline.md
git -c commit.gpgsign=false commit -m "Record ${PIPELINE_ID} baseline results awaiting review"
