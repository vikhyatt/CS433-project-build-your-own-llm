#!/bin/bash
#SBATCH --job-name=llm-codefocus
#SBATCH --account=cs-433
#SBATCH --partition=l40s
#SBATCH --qos=academic
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --time=08:00:00
#SBATCH --signal=B:USR1@300
#SBATCH --output=/home/vagrawal/cs433-llm/slurm/%x-%j.out
#SBATCH --error=/home/vagrawal/cs433-llm/slurm/%x-%j.err
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
source runs/kuma/paths.sh
source "$UV_PROJECT_ENVIRONMENT/bin/activate"
python -m scripts.kuma_smoke --verify-run "$KUMA_RUN_ROOT/attempts/${SMOKE_RUN_ID:?}" --recipe "${SMOKE_RECIPE:?}"
: "${KIND:?pretrain,sft384,sft768}" "${PREP_ID:?}" "${ATTEMPT_ID:?}"
RECIPE="configs/experiments/$ATTEMPT_ID.json"
python -m scripts.code_focus_study recipe --archive "$KUMA_ARCHIVE_ROOT/$PREP_ID" --kind "$KIND" --out "$RECIPE"
# Only resolved recipe is added; no executable source/config mutation after smoke.
git add -- "$RECIPE"
git -c commit.gpgsign=false commit -m "Pin admitted independent code-focus recipe for $ATTEMPT_ID"
python -m scripts.experiments plan --recipe "$RECIPE" --id "$ATTEMPT_ID" --output "$KUMA_RUN_ROOT/attempts" --nproc 1
export RECIPE
source runs/kuma/common.sh
