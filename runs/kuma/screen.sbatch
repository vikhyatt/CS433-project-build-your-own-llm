#!/bin/bash
# Stage A SFT mixture screening: native CPU packing replay, no training.
# Kuma's QOS rejects GPU-free jobs (QOSMinGRES), so one GPU is allocated but hidden from every process.
#SBATCH --job-name=llm-screen
#SBATCH --account=cs-433
#SBATCH --partition=l40s
#SBATCH --qos=academic
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --time=01:30:00
#SBATCH --signal=B:USR1@300
#SBATCH --output=/home/vagrawal/cs433-llm/slurm/%x-%j.out
#SBATCH --error=/home/vagrawal/cs433-llm/slurm/%x-%j.err
: "${RECIPE:?Set the committed screening recipe}"
export CUDA_VISIBLE_DEVICES=""
source runs/kuma/common.sh
