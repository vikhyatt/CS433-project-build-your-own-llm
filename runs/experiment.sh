#!/bin/bash
# =============================================================================
# CS-433 experiment runner: rebuilds the submission candidate from scratch.
#
# Written by amoussi for the F1 model (pretraining + SFT, branch pretraining/pt08-depth-anneal, commit bbe5e31);
# extended by achkrou (branch docs/report-achkrou) with the RL stage, the official
# evaluation and packaging, a dry-run mode for scripts/verify_runner.py, and an opt-in small-scale test mode.
# The data, tokenizer, pretraining and SFT commands are amoussi's, unchanged.
#
#   data (FineWeb 4 shards; FineMath-4+ split by a select-only rule into worked-calculation pages and the rest;
#         CodeParrot; six SFT catalog sources; the fixed RL problems)  ->  fixed tokenizer
#   ->  pretrain d12, 5176 steps, fineweb 14 / finemath_rest 16 / finemath_calc 16 / codeparrot 24   (70.00% of B)
#   ->  SFT 768 steps from the base model + optimizer (coverage-first control SFT, unchanged)        (10.39% of B)
#   ->  three branches from this SFT model, each:
#         finishing SFT: mostly short GSM8K solutions, MBPP, a little TinyGSM; 120-step schedule, step 60 (~0.10% of B)
#         native RL, math only: 2e7 sampled math tokens, 0 code tokens (fixed scripts/chat_rl.py)         (~0.70% of B)
#       The branches differ only in the weight of tinygsm_unknown in the finishing mixture: 0, 12, 36.
#   ->  uniform average of the weights of the three RL models (scripts/soup.py, no training): ONE model, submitted
#   ->  official evaluation  ->  packaging
#
# Total: ~82.8% of the 3e18 FLOP budget (the ledger of the average counts every stage of the three branches). Exploration attempts (Kuma, 1x L40S), official validation score:
#   pretraining 20261209-pretraining-pt10-f1-a01;  SFT 20261210-pretraining-pt15-f1-a01 (36.26) and -pt15-f1r-a01 (36.62);
#   average of the three branches (PT27, 14 December): 55.10 from F1, 53.46 from F1r; one branch alone (PT25 short,
#   PT26 unk12 / unk36): 51.40, 51.30, 51.56 from F1 and 50.98, 52.17, 49.94 from F1r;
#   the same with all of GSM8K instead of mostly its short solutions: PT22, 48.67 and 49.33.
#   Without the finishing SFT, the same RL gave 38.80 / 38.20 (PT20) and 38.99 / 39.13 (achkrou).
# Every branch uses its final RL checkpoint (token budget used up). Finishing step 60 was chosen over step 120 on the
# validation suite (PT21, PT22), and so was the short-solution mixture (PT23, PT25).
# The three averaged branches were fixed before scoring the average.
#
#   bash runs/experiment.sh                     # 1 GPU (every exploration run used 1 GPU)
#
# NPROC (number of GPUs) is accepted, but every stage always runs on ONE GPU, whatever its value:
#   - the pretraining loader (--mixture-unit=packed, nanochat/compute_mixture.py) supports one process only and
#     stops with an error under torchrun with more than one GPU;
#   - SFT loads the pretraining optimizer state, which is saved per GPU, so it needs the same number of GPUs.
# With NPROC > 1 the script prints a note and runs the same commands as with NPROC=1. Expect about 10 h on 1x L40S.
#
# Optional environment variables (none is needed; with none set, the exact full recipe above runs):
#   NANOCHAT_BASE_DIR   where data/checkpoints go (default $HOME/.cache/nanochat)
#   WANDB_RUN           wandb run name (default dummy = no wandb); only names the run
#   DRY_RUN=1           print every command instead of running it (used by scripts/verify_runner.py)
#   REPRO_SCALE=tiny    SMALL-SCALE RUNNER TEST ONLY: tiny data configs, depth 4, a few steps, 1e5 RL tokens.
#                       Never a submission candidate.
# =============================================================================
set -e
export OMP_NUM_THREADS=1
export NANOCHAT_BASE_DIR="${NANOCHAT_BASE_DIR:-$HOME/.cache/nanochat}"
NPROC="${NPROC:-1}"
WANDB_RUN="${WANDB_RUN:-dummy}"
TAG="${TAG:-d12_f1}"                   # tag of the base checkpoint
SFT_TAG="${SFT_TAG:-d12_f1_sft}"       # tag of the SFT checkpoint
FIN_TAG="${FIN_TAG:-d12_f1_fin}"       # tag of the finishing SFT checkpoints (+ -short, -unk12, -unk36)
RL_TAG="${RL_TAG:-d12_f1_rl}"          # tag of the RL checkpoints (+ the same suffixes)
SOUP_TAG="${SOUP_TAG:-d12_f1_mix3}"    # name of the averaged model (the submitted model)
OUT="${OUT:-submission}"

# ---- full recipe (the default) ----------------------------------------------------------------------------------
PT_DATA_CONFIG=configs/data/20261209-pt10-f1.json
SFT_DATA_CONFIG=configs/data/20261203-sft-full-catalog-v1.json
DEPTH=12
PT_ITERS=5176
PT_BATCH=512
DEVICE_BATCH=32
PT_EVAL_TOKENS=10485760
PT_EVAL_EVERY=250
PT_SAMPLE_EVERY=2000
SFT_ITERS=768
SFT_BATCH=512
SFT_EVAL_EVERY=200
SFT_EVAL_TOKENS=5242880
FIN_ITERS=120                          # length of the finishing LR schedule
FIN_STEP=60                            # the finishing checkpoint that RL starts from
FIN_EVAL_TOKENS=524288
RL_MATH_TOKENS=20000000
RL_CODE_TOKENS=0
RL_SAVE_EVERY=100
TOK_ARGS=""                            # the fixed tokenizer: no options
if [ "${REPRO_SCALE:-}" = "tiny" ]; then
    echo "REPRO_SCALE=tiny: SMALL-SCALE RUNNER TEST, not the submission recipe"
    PT_DATA_CONFIG=configs/data/repro-tiny-pretrain.json
    SFT_DATA_CONFIG=configs/data/repro-tiny-sft.json
    DEPTH=4; PT_ITERS=20; PT_BATCH=32; DEVICE_BATCH=32; PT_EVAL_TOKENS=65536; PT_EVAL_EVERY=10; PT_SAMPLE_EVERY=-1
    # SFT batch = 2 x device batch: with a single micro-step per update chat_sft's prefetch ends one update early and
    # saves step SFT_ITERS-1; with >= 2 micro-steps (16 in the full recipe) the last checkpoint is step SFT_ITERS
    SFT_ITERS=10; SFT_BATCH=64; SFT_EVAL_EVERY=5; SFT_EVAL_TOKENS=65536
    FIN_ITERS=4; FIN_STEP=2; FIN_EVAL_TOKENS=65536
    RL_MATH_TOKENS=100000; RL_SAVE_EVERY=1000
    TOK_ARGS="--smoke-test --max-chars=50000000"   # as runs/smoke_cpu.sh: tok_train refuses a non-4-shard fineweb otherwise
elif [ -n "${REPRO_SCALE:-}" ]; then
    echo "Unknown REPRO_SCALE=${REPRO_SCALE} (only 'tiny')"; exit 1
fi

run() { echo "+ $*"; if [ -z "${DRY_RUN:-}" ]; then "$@"; fi; }

mkdir -p "$NANOCHAT_BASE_DIR"

# Python environment (uv, pinned lockfile)
if [ -z "${DRY_RUN:-}" ]; then
    command -v uv &> /dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
    [ -d ".venv" ] || uv venv
    uv sync --frozen --extra gpu
    source .venv/bin/activate
fi

# One GPU for every stage, whatever NPROC is (see the header)
if [ "$NPROC" != "1" ]; then
    echo "NOTE: NPROC=$NPROC requested, but this recipe supports one GPU only: running every stage on 1 GPU."
fi
LAUNCH="python -m"

# -----------------------------------------------------------------------------
# Step 1: pretraining data (standard pipeline: dedup + decontamination + manifests).
# finemath_calc / finemath_rest: FineMath-4+ pages with >= 2 / < 2 explicit worked numeric calculations
# (scripts/pt10_math_filter.py; select-only, documents never modified, rule-based so data_flops = 0).
run python -m scripts.prepare_data --config=$PT_DATA_CONFIG --num-workers=8

# Step 2: tokenizer (fixed: unmodified fineweb, four shards, default settings)
run python -m scripts.tok_train $TOK_ARGS

# Step 3: SFT data (six full catalog sources, coverage-first control) and the fixed RL problems
run python -m scripts.prepare_data --config=$SFT_DATA_CONFIG \
    --only=gsm8k_full,mbpp_full,tinygsm_full,metamathqa_full,magicoder_full,smoltalk_full --num-workers=8
# gsm8k_short: GSM8K rows whose solution has one or two calculator calls (scripts/pt23_gsm_filter.py; select-only,
# text unmodified, rule-based so data_flops = 0). Used by the finishing SFT only.
run python -m scripts.prepare_data --config=configs/data/20261213-pt23-gsm-select.json --only=gsm8k_short --num-workers=8
# tinygsm_unknown: TinyGSM stories whose start or change is unknown and whose program agrees with the text
# (scripts/pt26_tinygsm_filter.py; select-only, data_flops = 0). Used by the finishing SFT only.
run python -m scripts.prepare_data --config=configs/data/20261213-pt26-tinygsm-unknown.json --only=tinygsm_unknown --num-workers=8
run python -m scripts.prepare_data --rl

# -----------------------------------------------------------------------------
# Step 4: pretraining, d12, 5176 steps (plan configs/plans/20261207-control768.json)
run $LAUNCH scripts.base_train \
    --depth=$DEPTH --aspect-ratio=64 --head-dim=128 --max-seq-len=1024 --window-pattern=L \
    --mixture=configs/mixtures/20261209-pt10-f1.json \
    --num-iterations=$PT_ITERS --batch-size=$PT_BATCH --device-batch-size=$DEVICE_BATCH \
    --embedding-lr=0.3 --unembedding-lr=0.008 --matrix-lr=0.02 --scalar-lr=0.5 --weight-decay=0.28 \
    --warmup-steps=40 --warmdown-ratio=0.65 --final-lr-frac=0.05 \
    --eval-every=$PT_EVAL_EVERY --eval-tokens=$PT_EVAL_TOKENS --sample-every=$PT_SAMPLE_EVERY --save-every=-1 --resume-from-step=-1 \
    --mixture-unit=packed --max-source-epochs=1 --repeat-sources=codeparrot,finemath_calc \
    --device-type=cuda --model-tag=$TAG --run=$WANDB_RUN

# -----------------------------------------------------------------------------
# Step 5: SFT, 768 steps from the base model and its optimizer (unchanged coverage-first control SFT).
run $LAUNCH scripts.chat_sft \
    --source=base --model-tag=$TAG --model-step=$PT_ITERS --output-tag=$SFT_TAG --load-optimizer=1 \
    --mixture=gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:1 \
    --num-iterations=$SFT_ITERS --max-seq-len=1024 --batch-size=$SFT_BATCH --device-batch-size=$DEVICE_BATCH \
    --embedding-lr=0.3 --unembedding-lr=0.008 --matrix-lr=0.02 \
    --init-lr-frac=0.8 --warmup-ratio=0.0 --warmdown-ratio=0.5 --final-lr-frac=0.0 \
    --eval-every=$SFT_EVAL_EVERY --eval-tokens=$SFT_EVAL_TOKENS --val-every=0 --val-max-problems=400 --val-suite=data/val \
    --save-every=-1 --device-type=cuda --run=$WANDB_RUN

# -----------------------------------------------------------------------------
# Steps 6 and 7, once per branch.
# Step 6: finishing SFT: a short second SFT stage whose math data is only GSM8K, the one source with calculator calls,
# mostly its solutions with one or two calls ("compute once, then stop"), so that the model also uses the calculator on
# plain arithmetic. MBPP and TinyGSM protect the code tasks. Catalog rows only, unmodified text. The schedule is 120
# steps; the step-60 checkpoint is used.
# Step 7: native RL (fixed scripts/chat_rl.py), math only: 2e7 sampled math tokens, 0 code tokens, from finishing step
# 60. Runs until the token budget is exhausted.
FIN_MIXTURE=gsm8k_short:12,gsm8k_full:1,mbpp_full:4,tinygsm_full:0.04
branch() { # name, finishing mixture
    run $LAUNCH scripts.chat_sft \
        --source=sft --model-tag=$SFT_TAG --model-step=$SFT_ITERS --output-tag=$FIN_TAG-$1 --load-optimizer=0 \
        --mixture=$2 \
        --num-iterations=$FIN_ITERS --max-seq-len=1024 --batch-size=64 --device-batch-size=32 \
        --embedding-lr=0.3 --unembedding-lr=0.008 --matrix-lr=0.02 \
        --init-lr-frac=0.3 --warmup-ratio=0.1 --warmdown-ratio=0.5 --final-lr-frac=0.0 \
        --eval-every=$FIN_STEP --eval-tokens=$FIN_EVAL_TOKENS --val-every=-1 --val-suite=data/val \
        --save-every=$FIN_STEP --device-type=cuda --run=$WANDB_RUN
    run $LAUNCH scripts.chat_rl \
        --source=sft --model-tag=$FIN_TAG-$1 --model-step=$FIN_STEP --output-tag=$RL_TAG-$1 \
        --math-tokens=$RL_MATH_TOKENS --code-tokens=$RL_CODE_TOKENS --save-every=$RL_SAVE_EVERY \
        --run=$WANDB_RUN --device-type=cuda
}
branch short $FIN_MIXTURE
branch unk12 $FIN_MIXTURE,tinygsm_unknown:12
branch unk36 $FIN_MIXTURE,tinygsm_unknown:36

# -----------------------------------------------------------------------------
# Step 8: the submitted model: uniform average of the weights of the three final RL checkpoints (no training)
RL_DIR="$NANOCHAT_BASE_DIR/chatrl_checkpoints/$RL_TAG"
MODEL="$NANOCHAT_BASE_DIR/soup_checkpoints/$SOUP_TAG"
run rm -rf "$MODEL"   # only a previous average made by this script: scripts.soup refuses an existing directory
run python -m scripts.soup --out="$MODEL" --tokenizer="$NANOCHAT_BASE_DIR/tokenizer" \
    "$RL_DIR-short" "$RL_DIR-unk12" "$RL_DIR-unk36"

# -----------------------------------------------------------------------------
# Step 9: evaluation on the validation suite (official solver, one GPU) + budget report
run mkdir -p results
run python -m scripts.evaluate --model="$MODEL" --suite=data/val --families=math,code --max-problems=-1 \
    --batch-size=256 --data-flops=0 --device-type=cuda --output=results/${SOUP_TAG}.json \
    --save-outputs=results/${SOUP_TAG}_outputs.jsonl

# Step 10: packaging (the data card notes are in experiments/report/data_card_draft.json), then the graders' check
run python -m scripts.make_submission --model "$MODEL" --runner runs/experiment.sh \
    --data-card experiments/report/data_card_draft.json --out $OUT/
run python -m scripts.evaluate --submission $OUT/
