#!/bin/bash
# Run one experiment recipe end to end with the recorder on one Kuma L40S.
#
#   sbatch --time=HH:MM:SS runs/kuma_recipe.sbatch <recipe.json> <attempt-id> <output-dir>
#
# Submit from the repository root of a CLEAN, committed checkout (the recorder refuses a dirty tree).
# Keep <output-dir> outside the checkout, e.g. /scratch/$USER/cs433-llm/attempts. Never reuse an attempt ID.
#SBATCH --job-name=llm-recipe
#SBATCH --account=cs-433
#SBATCH --partition=l40s
#SBATCH --qos=academic
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --output=slurm-%x-%j.out
set -euo pipefail
RECIPE="$1"; ID="$2"; OUT="$3"
cd "$SLURM_SUBMIT_DIR"
export PATH="$HOME/.local/bin:$PATH"
export HF_HOME="/scratch/$USER/cs433-llm/cache/huggingface"   # downloads to scratch, not the 100 GiB home
mkdir -p "$OUT" "$HF_HOME"
source .venv/bin/activate
echo "host=$(hostname) job=$SLURM_JOB_ID commit=$(git rev-parse HEAD) recipe=$RECIPE id=$ID out=$OUT"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
python -m scripts.experiments run --recipe "$RECIPE" --id "$ID" --output "$OUT" --nproc 1
