#!/bin/bash
#SBATCH --job-name=llm-research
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
# Submit from a fresh per-attempt clone. Dependencies must have sealed successfully.
set -euo pipefail
: "${ARM:?Set more_code, more_math, both or contract}"
: "${ATTEMPT_ID:?}"
cd "${SLURM_SUBMIT_DIR:?}"
source runs/kuma/paths.sh
source "$UV_PROJECT_ENVIRONMENT/bin/activate"
test -z "$(git status --porcelain --untracked-files=all)"
export RECIPE="configs/experiments/${ATTEMPT_ID}.json"
# Only the generated hash-pinned recipe is committed here. All executable files
# must match the successful smoke and preparation source hashes in admission.
if [ "$ARM" = contract ]; then
    python -m scripts.python_contract_study recipe --kind=contract --output="$RECIPE"
else
    python -m scripts.mixture_sweep recipe --kind="$ARM" --output="$RECIPE"
fi
git add -- "$RECIPE"
git -c user.name='Vikhyat experiment recorder' -c user.email='vagrawal@users.noreply.github.com' commit -m "Pin prepared inputs for $ATTEMPT_ID"
python -m scripts.experiments plan --recipe "$RECIPE" --id "$ATTEMPT_ID" --output "$KUMA_RUN_ROOT/attempts"
source runs/kuma/common.sh
