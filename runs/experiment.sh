#!/bin/bash
# =============================================================================
# CS-433 experiment runner: rebuilds the candidate model F1 from scratch.
# Candidate status: personal exploration, not yet reviewed by a teammate; NOT submitted.
#
#   data (FineWeb 4 shards; FineMath-4+ split by a select-only rule into worked-calculation pages and the rest;
#         CodeParrot; six SFT catalog sources)  ->  fixed tokenizer
#   ->  pretrain d12, 5176 steps, fineweb 14 / finemath_rest 16 / finemath_calc 16 / codeparrot 24   (70.00% of B)
#   ->  SFT 768 steps from the base model + optimizer (coverage-first control SFT, unchanged)        (10.39% of B)
#   ->  official evaluation  ->  packaging
#
# Total: 80.39% of the 3e18 FLOP budget. Exploration attempts (Kuma, 1x L40S):
#   pretraining 20261209-pretraining-pt10-f1-a01;
#   SFT + evaluation 20261210-pretraining-pt15-f1-a01 (36.26) and 20261210-pretraining-pt15-f1r-a01 (36.62).
# See experiments/studies/f1_worked_calculations_20261210.md.
#
#   bash runs/experiment.sh                     # 1 GPU
#   NPROC=4 bash runs/experiment.sh             # 4 GPUs on one node
# =============================================================================
set -e
export OMP_NUM_THREADS=1
export NANOCHAT_BASE_DIR="${NANOCHAT_BASE_DIR:-$HOME/.cache/nanochat}"
NPROC="${NPROC:-1}"
WANDB_RUN="${WANDB_RUN:-dummy}"
TAG="${TAG:-d12_f1}"                   # tag of the base checkpoint
SFT_TAG="${SFT_TAG:-d12_f1_sft}"       # tag of the SFT checkpoint
mkdir -p "$NANOCHAT_BASE_DIR"

# Python environment (uv, pinned lockfile)
command -v uv &> /dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
[ -d ".venv" ] || uv venv
uv sync --frozen --extra gpu
source .venv/bin/activate

if [ "$NPROC" -gt 1 ]; then LAUNCH="torchrun --standalone --nproc_per_node=$NPROC -m"; SEP="--"; else LAUNCH="python -m"; SEP=""; fi

# -----------------------------------------------------------------------------
# Step 1: pretraining data (standard pipeline: dedup + decontamination + manifests).
# finemath_calc / finemath_rest: FineMath-4+ pages with >= 2 / < 2 explicit worked numeric calculations
# (scripts/pt10_math_filter.py; select-only, documents never modified, rule-based so data_flops = 0).
python -m scripts.prepare_data --config=configs/data/20261209-pt10-f1.json --num-workers=8

# Step 2: tokenizer (fixed: unmodified fineweb, four shards, default settings)
python -m scripts.tok_train

# Step 3: SFT data (six full catalog sources, coverage-first control)
python -m scripts.prepare_data --config=configs/data/20261203-sft-full-catalog-v1.json \
    --only=gsm8k_full,mbpp_full,tinygsm_full,metamathqa_full,magicoder_full,smoltalk_full --num-workers=8

# -----------------------------------------------------------------------------
# Step 4: pretraining, d12, 5176 steps (plan configs/plans/20261207-control768.json)
$LAUNCH scripts.base_train $SEP \
    --depth=12 --aspect-ratio=64 --head-dim=128 --max-seq-len=1024 --window-pattern=L \
    --mixture=configs/mixtures/20261209-pt10-f1.json \
    --num-iterations=5176 --batch-size=512 --device-batch-size=32 \
    --embedding-lr=0.3 --unembedding-lr=0.008 --matrix-lr=0.02 --scalar-lr=0.5 --weight-decay=0.28 \
    --warmup-steps=40 --warmdown-ratio=0.65 --final-lr-frac=0.05 \
    --eval-every=250 --eval-tokens=10485760 --sample-every=2000 --save-every=-1 --resume-from-step=-1 \
    --mixture-unit=packed --max-source-epochs=1 --repeat-sources=codeparrot,finemath_calc \
    --device-type=cuda --model-tag=$TAG --run=$WANDB_RUN

# -----------------------------------------------------------------------------
# Step 5: SFT, 768 steps from the base model and its optimizer (unchanged coverage-first control SFT).
# The final step 768 is the submitted checkpoint (preselected, not chosen on validation).
$LAUNCH scripts.chat_sft $SEP \
    --source=base --model-tag=$TAG --model-step=5176 --output-tag=$SFT_TAG --load-optimizer=1 \
    --mixture=gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:1 \
    --num-iterations=768 --max-seq-len=1024 --batch-size=512 --device-batch-size=32 \
    --embedding-lr=0.3 --unembedding-lr=0.008 --matrix-lr=0.02 \
    --init-lr-frac=0.8 --warmup-ratio=0.0 --warmdown-ratio=0.5 --final-lr-frac=0.0 \
    --eval-every=200 --eval-tokens=5242880 --val-every=0 --val-max-problems=400 --val-suite=data/val \
    --save-every=-1 --device-type=cuda --run=$WANDB_RUN

# -----------------------------------------------------------------------------
# Step 6: evaluation on the validation suite (official solver, one GPU) + budget report
mkdir -p results
python -m scripts.evaluate --model=sft:$SFT_TAG:768 --suite=data/val --families=math,code --max-problems=-1 \
    --batch-size=256 --data-flops=0 --device-type=cuda --output=results/${SFT_TAG}.json

# Step 7: packaging (then fill in how_used / notes in submission/data_card.json)
python -m scripts.make_submission --model sft:$SFT_TAG:768 --runner runs/experiment.sh --out submission/
