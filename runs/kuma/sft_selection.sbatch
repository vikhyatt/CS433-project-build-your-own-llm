#!/bin/bash
#SBATCH --job-name=llm-selection
#SBATCH --account=cs-433
#SBATCH --partition=l40s
#SBATCH --qos=academic
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --time=03:00:00
#SBATCH --signal=B:USR1@300
#SBATCH --output=/home/vagrawal/cs433-llm/slurm/%x-%j.out
#SBATCH --error=/home/vagrawal/cs433-llm/slurm/%x-%j.err
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
source runs/kuma/paths.sh
source "$UV_PROJECT_ENVIRONMENT/bin/activate"
: "${KIND:?complete_code,diversity_code,moderate_code}" "${ATTEMPT_ID:?}"
test -z "$(git status --porcelain --untracked-files=all)"
python -m scripts.kuma_smoke --verify-run \
 "$KUMA_RUN_ROOT/attempts/20261204-vagrawal-selection-01-smoke-a01" \
 --recipe configs/experiments/20261204-vagrawal-selection-01-smoke.json
RECIPE="configs/experiments/$ATTEMPT_ID.json"
python -m scripts.sft_selection_study recipe --kind "$KIND" --output "$RECIPE"
git add -- "$RECIPE"
git -c commit.gpgsign=false commit -m "Pin selected-source recipe for $ATTEMPT_ID"
export RECIPE
python -m scripts.experiments plan --recipe "$RECIPE" --id "$ATTEMPT_ID" --output "$KUMA_RUN_ROOT/attempts" --nproc 1
source runs/kuma/common.sh
