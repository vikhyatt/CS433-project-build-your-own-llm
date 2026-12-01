#!/bin/bash
# Sourced by sbatch files; do not source from an interactive login shell.
set -euo pipefail
: "${SLURM_JOB_ID:?Submit with sbatch}"
: "${ATTEMPT_ID:?Set a new ATTEMPT_ID before submission}"
cd "${SLURM_SUBMIT_DIR:?Submit from the committed repository root}"
source runs/kuma/paths.sh
test -f AGENTS.md
test "${SLURM_JOB_ACCOUNT:?}" = cs-433
test "${SLURM_JOB_PARTITION:?}" = l40s
test -z "$(git status --porcelain --untracked-files=all)"
source "$UV_PROJECT_ENVIRONMENT/bin/activate"
exec python -m scripts.kuma_run --recipe "$RECIPE" --id "$ATTEMPT_ID" \
    --output "$KUMA_RUN_ROOT/attempts" --telemetry "$KUMA_HOME_ROOT/telemetry" \
    --archive "$KUMA_ARCHIVE_ROOT" --archive-policy "$KUMA_ARCHIVE_POLICY"
