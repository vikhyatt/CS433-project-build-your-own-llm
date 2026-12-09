#!/bin/bash
#SBATCH --job-name=llm-budget95
#SBATCH --account=cs-433
#SBATCH --partition=l40s
#SBATCH --qos=academic
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --time=12:00:00
#SBATCH --signal=B:USR1@900
#SBATCH --output=/home/vagrawal/cs433-llm/slurm/%x-%j.out
#SBATCH --error=/home/vagrawal/cs433-llm/slurm/%x-%j.err
set -euo pipefail
: "${ARM:?Set frozen study arm}"
: "${ATTEMPT_ID:?Set fresh attempt ID}"
cd "${SLURM_SUBMIT_DIR:?}"
source runs/kuma/paths.sh
source "$UV_PROJECT_ENVIRONMENT/bin/activate"
test -z "$(git status --porcelain --untracked-files=all)"
export RECIPE="configs/experiments/${ATTEMPT_ID}.json"
python -m scripts.budget95_study recipe --kind="$ARM" --output="$RECIPE"
git add -- "$RECIPE"
git -c user.name='Vikhyat experiment recorder' -c user.email='vagrawal@users.noreply.github.com' commit -m "Pin prepared inputs for $ATTEMPT_ID"
python -m scripts.experiments plan --recipe "$RECIPE" --id "$ATTEMPT_ID" --output "$KUMA_RUN_ROOT/attempts"
source runs/kuma/common.sh
