#!/bin/bash
# Source from the repository root. Personal home is durable; scratch is active I/O.
export KUMA_HOME_ROOT="${KUMA_HOME_ROOT:-/home/vagrawal/cs433-llm}"
export KUMA_RUN_ROOT="${KUMA_RUN_ROOT:-/scratch/vagrawal/cs433-llm}"
# User authorized temporary scratch retention for this project on 2026-12-01.
export KUMA_ARCHIVE_POLICY="${KUMA_ARCHIVE_POLICY:-scratch}"
if [ "$KUMA_ARCHIVE_POLICY" = scratch ]; then
    export KUMA_ARCHIVE_ROOT="$KUMA_RUN_ROOT/archives"
else
    export KUMA_ARCHIVE_ROOT="$KUMA_HOME_ROOT/archives"
fi
export KUMA_QUOTA_SNAPSHOT="$KUMA_HOME_ROOT/storage/home-quota.json"
export UV_PROJECT_ENVIRONMENT="${UV_PROJECT_ENVIRONMENT:-$KUMA_HOME_ROOT/environment/.venv}"
export UV_CACHE_DIR="$KUMA_RUN_ROOT/cache/uv"
export UV_LINK_MODE=copy
export HF_HOME="$KUMA_RUN_ROOT/cache/huggingface"
export TORCHINDUCTOR_CACHE_DIR="$KUMA_RUN_ROOT/cache/torchinductor"
export TRITON_CACHE_DIR="$KUMA_RUN_ROOT/cache/triton"
export CUDA_CACHE_PATH="$KUMA_RUN_ROOT/cache/cuda"
export XDG_CACHE_HOME="$KUMA_RUN_ROOT/cache/xdg"
export WANDB_CACHE_DIR="$KUMA_RUN_ROOT/cache/wandb"
export WANDB_DATA_DIR="$KUMA_RUN_ROOT/cache/wandb-data"
export TMPDIR="$KUMA_RUN_ROOT/tmp"
export PATH="/usr/local/bin:$HOME/.local/bin:$PATH"
export OMP_NUM_THREADS=1
export PYTHONUNBUFFERED=1
mkdir -p "$KUMA_RUN_ROOT/attempts" "$KUMA_RUN_ROOT/tmp" "$KUMA_RUN_ROOT/cache" \
    "$KUMA_HOME_ROOT/slurm" "$KUMA_HOME_ROOT/telemetry" "$KUMA_ARCHIVE_ROOT"
