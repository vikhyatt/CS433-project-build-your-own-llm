#!/bin/bash
# PT27: average the weights of finished RL models (no training) and score each average with the official evaluator.
#
#   sbatch runs/kuma_pt27_soup.sbatch <new-output-dir>
#
# Ingredients: the final RL checkpoints of PT25 (short, w8, both) and PT26 (unk12, unk36), from F1 and F1r.
# The sets are fixed in advance. Primary: mix3 (short + unk12 + unk36) on each parent. The others are secondary.
# Rule: adopt mix3 only if BOTH parents score above 51.19, their mean is at least 52.2, and no subset collapses.
# Each soup's budget (every ingredient paid, shared stages once) is in its log line and in <name>.json.
#SBATCH --job-name=pt27-soup
#SBATCH --account=cs-433
#SBATCH --partition=l40s
#SBATCH --qos=academic
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --time=01:00:00
#SBATCH --output=slurm-%x-%j.out
set -euo pipefail
OUT="$1"
A="/scratch/$USER/cs433-llm/attempts"
cd "$SLURM_SUBMIT_DIR"
source .venv/bin/activate
export OMP_NUM_THREADS=1 PYTHONHASHSEED=0
[ ! -e "$OUT" ] || { echo "$OUT exists: give a new directory"; exit 1; }
mkdir -p "$OUT/base"
export NANOCHAT_BASE_DIR="$OUT/base"
echo "job=$SLURM_JOB_ID commit=$(git rev-parse HEAD) out=$OUT"

ck() {  # arm parent -> RL checkpoint directory
    case "$1" in
        short|w8|both) run="20261213-pretraining-pt25-combine-$2-a01" ;;
        unk12|unk36)   run="20261213-pretraining-pt26-unknown-$2-a01" ;;
    esac
    echo "$A/$run/base/chatrl_checkpoints/$run-$1-rl"
}
TOKENIZER="$A/20261213-pretraining-pt25-combine-f1-a01/base/tokenizer"
soup() {  # name, then ingredient directories
    name="$1"; shift
    echo "===== $name"
    python -m scripts.soup --out="$OUT/$name" --tokenizer="$TOKENIZER" "$@"
    python -m scripts.capture_eval --model="$OUT/$name" --stem="$OUT/$name-eval"
}
for p in f1 f1r; do for a in short w8 both unk12 unk36; do
    [ -d "$(ck $a $p)" ] || { echo "missing: $(ck $a $p)"; exit 1; }
done; done
soup mix3-f1  "$(ck short f1)"  "$(ck unk12 f1)"  "$(ck unk36 f1)"
soup mix3-f1r "$(ck short f1r)" "$(ck unk12 f1r)" "$(ck unk36 f1r)"
soup all5-f1  "$(ck short f1)"  "$(ck unk12 f1)"  "$(ck unk36 f1)"  "$(ck w8 f1)"  "$(ck both f1)"
soup all5-f1r "$(ck short f1r)" "$(ck unk12 f1r)" "$(ck unk36 f1r)" "$(ck w8 f1r)" "$(ck both f1r)"
soup mix6 "$(ck short f1)" "$(ck unk12 f1)" "$(ck unk36 f1)" "$(ck short f1r)" "$(ck unk12 f1r)" "$(ck unk36 f1r)"
echo "all soups done"
