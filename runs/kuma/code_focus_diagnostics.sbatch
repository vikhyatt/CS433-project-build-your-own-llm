#!/bin/bash
#SBATCH --job-name=llm-codefocusdiag
#SBATCH --account=cs-433
#SBATCH --partition=l40s
#SBATCH --qos=academic
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --time=00:30:00
#SBATCH --signal=B:USR1@120
#SBATCH --output=/home/vagrawal/cs433-llm/slurm/%x-%j.out
#SBATCH --error=/home/vagrawal/cs433-llm/slurm/%x-%j.err
export RECIPE="configs/experiments/20261202-vagrawal-codefocusdiag-01.json"
source runs/kuma/common.sh
