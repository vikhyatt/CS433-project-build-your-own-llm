#!/bin/bash
#SBATCH --job-name=llm-repro
#SBATCH --account=cs-433
#SBATCH --partition=l40s
#SBATCH --qos=academic
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --time=16:00:00
#SBATCH --output=/home/vagrawal/cs433-llm/slurm/%x-%j.out
#SBATCH --error=/home/vagrawal/cs433-llm/slurm/%x-%j.err
# (team default log paths, as in train.sbatch; achkrou submits with --output/--error under $HOME/cs433-llm/slurm)
# Reproducibility test of runs/experiment.sh (achkrou, campaign 8): runs the committed runner, unchanged, from an
# immutable clone of the submitted commit on a FRESH NANOCHAT_BASE_DIR, with W&B online, then records evidence
# (logs, exit code, checkpoint hashes, results, package) under $KUMA_RUN_ROOT/repro/$ATTEMPT_ID.
#   sbatch ... --export=ALL,ATTEMPT_ID=<new id>,COMMIT=$(git rev-parse HEAD)[,REPRO_SCALE=tiny] runs/kuma/reproduce.sbatch
# REPRO_SCALE=tiny is the runner's opt-in small-scale test; without it the exact full recipe runs.
set -euo pipefail
: "${SLURM_JOB_ID:?Submit with sbatch}"
: "${ATTEMPT_ID:?Set a new ATTEMPT_ID before submission}"
cd "${SLURM_SUBMIT_DIR:?Submit from the committed repository root}"
source runs/kuma/paths.sh
test "${SLURM_JOB_ACCOUNT:?}" = cs-433
test "${SLURM_JOB_PARTITION:?}" = l40s
: "${COMMIT:?Pass the committed revision to reproduce: --export=ALL,COMMIT=$(git rev-parse HEAD),...}"
git cat-file -e "$COMMIT^{commit}"     # the job runs that commit in a fresh clone; later edits of the checkout do not matter
DIR="$KUMA_RUN_ROOT/repro/$ATTEMPT_ID"
test ! -e "$DIR"                       # never reuse an attempt ID or a base directory
mkdir -p "$DIR/logs" "$DIR/evidence"
git clone --quiet --no-hardlinks "$SLURM_SUBMIT_DIR" "$DIR/src"
git -C "$DIR/src" checkout --quiet "$COMMIT"
test -z "$(git -C "$DIR/src" status --porcelain --untracked-files=all)"
ln -s "$UV_PROJECT_ENVIRONMENT" "$DIR/src/.venv"   # the pinned environment (uv sync --frozen makes no change)
{ echo "attempt=$ATTEMPT_ID"; echo "commit=$COMMIT"; echo "slurm_job_id=$SLURM_JOB_ID"; echo "node=$(hostname)";
  echo "repro_scale=${REPRO_SCALE:-full}"; echo "started=$(date -u +%FT%TZ)"; nvidia-smi --query-gpu=name --format=csv,noheader; } \
  > "$DIR/evidence/run_info.txt"
export NANOCHAT_BASE_DIR="$DIR/base" OUT="$DIR/submission"
export WANDB_MODE=online WANDB_RUN="$ATTEMPT_ID" WANDB_RUN_GROUP="$ATTEMPT_ID" WANDB_DIR="$KUMA_HOME_ROOT/telemetry/$ATTEMPT_ID"
export PYTHONUNBUFFERED=1
mkdir -p "$WANDB_DIR"
set +e
( cd "$DIR/src" && bash runs/experiment.sh ) > "$DIR/logs/experiment.log" 2>&1
code=$?
set -e
echo "exit_code=$code" >> "$DIR/evidence/run_info.txt"
echo "finished=$(date -u +%FT%TZ)" >> "$DIR/evidence/run_info.txt"
# evidence: checkpoint/package hashes, metadata, manifests, results (small files only)
( cd "$DIR" && find base/base_checkpoints base/chatsft_checkpoints base/chatrl_checkpoints submission -type f \
      \( -name '*.pt' -o -name '*.json' \) 2>/dev/null | sort | xargs -r sha256sum ) > "$DIR/evidence/SHA256SUMS" || true
( cd "$DIR" && find base/data -name manifest.json | sort | xargs -r sha256sum ) > "$DIR/evidence/MANIFESTS.sha256" || true
cp -p "$DIR"/src/results/* "$DIR/evidence/" 2>/dev/null || true
for f in submission/submission.json submission/data_card.json submission/data_manifest.json; do
    [ -f "$DIR/$f" ] && cp -p "$DIR/$f" "$DIR/evidence/"
done
( cd "$DIR" && find base -name 'meta_*.json' -path '*checkpoints*' | xargs -r cp -p --parents -t evidence ) || true
exit $code
