#!/bin/bash
#SBATCH --job-name=llm-codeprep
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
python -m scripts.kuma_smoke --verify-run "$KUMA_RUN_ROOT/attempts/${SMOKE_RUN_ID:?}" --recipe "${SMOKE_RECIPE:?}"
export RECIPE=configs/experiments/20261202-vagrawal-codefocus-01-prep.json
source runs/kuma/common.sh
