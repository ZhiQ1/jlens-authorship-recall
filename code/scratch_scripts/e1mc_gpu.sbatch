#!/bin/bash
#SBATCH -J e1mc_gpu
#SBATCH -p gpu,gpu-short
#SBATCH --account=cs7980.202710
#SBATCH --gres=gpu:a100:1
#SBATCH --constraint=a100@80g
#SBATCH -c 8
#SBATCH --mem=96G
#SBATCH -t 01:00:00
#SBATCH -o /scratch/zhang.zhiqi2/jlens/381_stage13/logs/e1mc/gpu_%x_%j.log
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=zhang.zhiqi2@northeastern.edu
# E1 inside the MC prompt (Stage 13), GPU worker, 2026-12-01. env: CMD (run|trial), SHARDS ('_'-separated or a-b), MAXMIN.
# Skips finished shards; stops itself before the time limit; checks WARN only; exit != 0 only on a code crash.
export HF_HOME=/scratch/zhang.zhiqi2/hf HF_HUB_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
echo "$(date -Is) e1mc ${CMD} job $SLURM_JOB_ID on $(hostname) SHARDS=${SHARDS:-all}"
nvidia-smi --query-gpu=name,memory.total --format=csv || echo "WARN nvidia-smi failed"
cd /home/zhang.zhiqi2/jlens_work/13_stage13
T0=$(date +%s)
/home/zhang.zhiqi2/conda-envs/jlens/bin/python -u e1mc.py ${CMD} --shards "${SHARDS:-all}" --max-minutes "${MAXMIN:-50}"; RC=$?
echo "$(date -Is) ${CMD} exit $RC elapsed_s=$(( $(date +%s) - T0 ))"; exit $RC
