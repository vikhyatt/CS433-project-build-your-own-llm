#!/bin/bash
# Sourced by sbatch files; do not source from an interactive login shell.
set -euo pipefail
: "${SLURM_JOB_ID:?Submit with sbatch}"
: "${ATTEMPT_ID:?Set a new ATTEMPT_ID before submission}"
export KUMA_WORK_DIR="${KUMA_WORK_DIR:-/work/cs-433/claude_bots/vagrawal}"
export UV_CACHE_DIR="${UV_CACHE_DIR:-$KUMA_WORK_DIR/cache/uv}"
export HF_HOME="${HF_HOME:-$KUMA_WORK_DIR/cache/huggingface}"
export UV_PROJECT_ENVIRONMENT="${UV_PROJECT_ENVIRONMENT:-$KUMA_WORK_DIR/environment/.venv}"
export OMP_NUM_THREADS=1
export PYTHONUNBUFFERED=1
cd "${SLURM_SUBMIT_DIR:?Submit from the committed repository root}"
test -f AGENTS.md
test "${SLURM_JOB_ACCOUNT:?}" = cs-433
test "${SLURM_JOB_PARTITION:?}" = l40s
test -z "$(git status --porcelain --untracked-files=all)"
mkdir -p "$KUMA_WORK_DIR/attempts" "$KUMA_WORK_DIR/telemetry"
source "$UV_PROJECT_ENVIRONMENT/bin/activate"
exec python -m scripts.kuma_run --recipe "$RECIPE" --id "$ATTEMPT_ID" \
    --output "$KUMA_WORK_DIR/attempts" --telemetry "$KUMA_WORK_DIR/telemetry"
