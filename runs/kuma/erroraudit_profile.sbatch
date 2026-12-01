#!/bin/bash
#SBATCH --job-name=llm-sftprofile
#SBATCH --account=cs-433
#SBATCH --partition=l40s
#SBATCH --qos=academic
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --time=00:10:00
#SBATCH --signal=B:USR1@60
#SBATCH --output=/home/vagrawal/cs433-llm/slurm/%x-%j.out
#SBATCH --error=/home/vagrawal/cs433-llm/slurm/%x-%j.err
export RECIPE="configs/experiments/20261201-vagrawal-erroraudit-profile-02.json"
source runs/kuma/common.sh
