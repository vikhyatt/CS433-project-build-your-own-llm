#!/bin/bash
#SBATCH --job-name=llm-sftquality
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
source runs/kuma/paths.sh
source "$UV_PROJECT_ENVIRONMENT/bin/activate"
: "${KIND:?prep,chat,code,codeparent,scale90}" "${ATTEMPT_ID:?}"
python -m scripts.kuma_smoke --verify-run "$KUMA_RUN_ROOT/attempts/${SMOKE_RUN_ID:?}" --recipe "${SMOKE_RECIPE:?}"
if [ "$KIND" = prep ]; then
    export RECIPE=configs/experiments/20261202-vagrawal-sftquality-02-prep.json
else
    RECIPE="configs/experiments/$ATTEMPT_ID.json"
    python -m scripts.sft_quality_study recipe --archive "$KUMA_ARCHIVE_ROOT/${PREP_ID:?}" --prep-id "$PREP_ID" --kind "$KIND" --output "$RECIPE"
    git add -- "$RECIPE"
    git -c commit.gpgsign=false commit -m "Pin admitted SFT quality recipe for $ATTEMPT_ID"
    export RECIPE
fi
python -m scripts.experiments plan --recipe "$RECIPE" --id "$ATTEMPT_ID" --output "$KUMA_RUN_ROOT/attempts" --nproc 1
source runs/kuma/common.sh
