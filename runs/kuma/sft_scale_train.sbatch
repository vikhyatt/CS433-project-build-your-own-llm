#!/bin/bash
#SBATCH --job-name=llm-sftscale
#SBATCH --account=cs-433
#SBATCH --partition=l40s
#SBATCH --qos=academic
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --time=02:00:00
#SBATCH --signal=B:USR1@300
#SBATCH --output=/home/vagrawal/cs433-llm/slurm/%x-%j.out
#SBATCH --error=/home/vagrawal/cs433-llm/slurm/%x-%j.err
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
: "${STEPS:?}" "${PREP_ID:?}" "${ATTEMPT_ID:?}" "${SMOKE_RUN_ID:?}" "${SMOKE_RECIPE:?}"
source runs/kuma/paths.sh
source "$UV_PROJECT_ENVIRONMENT/bin/activate"
python -m scripts.kuma_smoke --verify-run "$KUMA_RUN_ROOT/attempts/$SMOKE_RUN_ID" --recipe "$SMOKE_RECIPE"
RECIPE="configs/experiments/${ATTEMPT_ID%-sft-a*}-sft.json"
python -m scripts.sft_scale_study recipe --prepared "$KUMA_RUN_ROOT/attempts/$PREP_ID" \
    --archive "$KUMA_ARCHIVE_ROOT/$PREP_ID" --steps "$STEPS" --out "$RECIPE"
# Only resolved data hashes/mixture are added; executable source already passed smoke.
git add -- "$RECIPE"
git -c commit.gpgsign=false commit -m "Pin audited six-source SFT inputs for $ATTEMPT_ID"
python -m scripts.experiments plan --recipe "$RECIPE" --id "$ATTEMPT_ID" --output "$KUMA_RUN_ROOT/attempts" --nproc 1
export RECIPE
source runs/kuma/common.sh
