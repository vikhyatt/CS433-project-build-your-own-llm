#!/bin/bash
#SBATCH --job-name=llm-data-prep
#SBATCH --account=cs-433
#SBATCH --partition=l40s
#SBATCH --qos=academic
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --time=04:00:00
#SBATCH --signal=B:USR1@900
#SBATCH --output=/work/cs-433/claude_bots/vagrawal/slurm/%x-%j.out
#SBATCH --error=/work/cs-433/claude_bots/vagrawal/slurm/%x-%j.err
export RECIPE=configs/experiments/kuma_prepare_baseline_v1.json
source runs/kuma/common.sh
