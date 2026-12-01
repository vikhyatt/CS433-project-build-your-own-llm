#!/bin/bash
#SBATCH --job-name=llm-data-next
#SBATCH --account=cs-433
#SBATCH --partition=l40s
#SBATCH --qos=academic
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --time=10:00:00
#SBATCH --signal=B:USR1@600
#SBATCH --output=/home/vagrawal/cs433-llm/slurm/%x-%j.out
#SBATCH --error=/home/vagrawal/cs433-llm/slurm/%x-%j.err
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
: "${DESIGN:?}" "${ATTEMPT_ID:?}" "${SMOKE_RUN_ID:?}" "${SMOKE_RECIPE:?}"
source runs/kuma/paths.sh
source "$UV_PROJECT_ENVIRONMENT/bin/activate"
python -m scripts.kuma_smoke --verify-run "$KUMA_RUN_ROOT/attempts/$SMOKE_RUN_ID" --recipe "$SMOKE_RECIPE"
if [ "$DESIGN" = basicfilter ]; then
    : "${PREP_ID:?}"
    RECIPE=configs/experiments/20261201-vagrawal-basicfilter-01-data.json
    python -m scripts.pretrain_data_study recipe --prepared "$KUMA_RUN_ROOT/attempts/$PREP_ID" \
        --archive "$KUMA_ARCHIVE_ROOT/$PREP_ID" --out "$RECIPE"
    git add -- "$RECIPE"
    git -c commit.gpgsign=false commit -m "Pin admitted filtered data for $ATTEMPT_ID"
elif [ "$DESIGN" = scale85 ]; then
    RECIPE=configs/experiments/20261201-vagrawal-scale85-01-data.json
else
    echo "Unknown DESIGN" >&2
    exit 1
fi
python -m scripts.experiments plan --recipe "$RECIPE" --id "$ATTEMPT_ID" --output "$KUMA_RUN_ROOT/attempts" --nproc 1
export RECIPE
source runs/kuma/common.sh
