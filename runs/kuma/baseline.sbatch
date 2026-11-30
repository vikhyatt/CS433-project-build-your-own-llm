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
#SBATCH --output=/work/cs-433/claude_bots/vagrawal/slurm/%x-%j.out
#SBATCH --error=/work/cs-433/claude_bots/vagrawal/slurm/%x-%j.err
set -euo pipefail
: "${PIPELINE_ID:?Set a unique PIPELINE_ID}"
export KUMA_WORK_DIR="${KUMA_WORK_DIR:-/work/cs-433/claude_bots/vagrawal}"
export UV_PROJECT_ENVIRONMENT="${UV_PROJECT_ENVIRONMENT:-$KUMA_WORK_DIR/environment/.venv}"
export UV_CACHE_DIR="$KUMA_WORK_DIR/cache/uv"
export HF_HOME="$KUMA_WORK_DIR/cache/huggingface"
export OMP_NUM_THREADS=1
export PYTHONUNBUFFERED=1
cd "${SLURM_SUBMIT_DIR:?}"
source "$UV_PROJECT_ENVIRONMENT/bin/activate"
# Forward Slurm's advance warning to the active wrapper; it stops/seals the recorder.
child=
stopping=0
stop() { stopping=1; if [ -n "$child" ]; then kill -TERM "$child" 2>/dev/null || true; fi; }
trap stop USR1 TERM INT
run_phase() {
    test "$stopping" = 0
    python -m scripts.kuma_run --recipe "$1" --id "$2" \
        --output "$KUMA_WORK_DIR/attempts" --telemetry "$KUMA_WORK_DIR/telemetry" &
    child=$!
    # Bash wait may be interrupted by the trap; allow the recorder to finish sealing.
    if wait "$child"; then phase_code=0; else phase_code=$?; fi
    if [ "$stopping" != 0 ]; then wait "$child" 2>/dev/null || true; exit 130; fi
    child=
    return "$phase_code"
}
SMOKE_RUN="$KUMA_WORK_DIR/attempts/${PIPELINE_ID}-smoke-a01"
if [ -e "$SMOKE_RUN" ]; then
    python -m scripts.kuma_smoke --verify-run "$SMOKE_RUN"
else
    run_phase configs/experiments/kuma_smoke_v1.json "${PIPELINE_ID}-smoke-a01"
fi
run_phase configs/experiments/kuma_prepare_baseline_v1.json "${PIPELINE_ID}-prep-a01"
RECIPE="configs/experiments/${PIPELINE_ID}-baseline.json"
python -m scripts.kuma_recipe --prepared-run "$KUMA_WORK_DIR/attempts/${PIPELINE_ID}-prep-a01" --out "$RECIPE"
# No recorder is active here. Pin the generated hashes in a new source commit.
git add -- "$RECIPE"
git -c commit.gpgsign=false commit -m "Pin prepared assets for ${PIPELINE_ID} baseline"
python -m scripts.experiments plan --recipe "$RECIPE" --id "${PIPELINE_ID}-baseline-a01" \
    --output "$KUMA_WORK_DIR/attempts" --nproc 1
run_phase "$RECIPE" "${PIPELINE_ID}-baseline-a01"
python -m scripts.kuma_collect --pipeline-id "$PIPELINE_ID" --output-root "$KUMA_WORK_DIR/attempts"
git add -- "experiments/records/${PIPELINE_ID}-smoke-a01" "experiments/records/${PIPELINE_ID}-prep-a01" \
    "experiments/records/${PIPELINE_ID}-baseline-a01" experiments/index.md experiments/people/data.md experiments/baseline.md
git -c commit.gpgsign=false commit -m "Record ${PIPELINE_ID} baseline results awaiting review"
