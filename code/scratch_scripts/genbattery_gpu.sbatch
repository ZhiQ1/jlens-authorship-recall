#!/bin/bash
#SBATCH -J gb_gpu
#SBATCH -p gpu,gpu-short
#SBATCH --account=cs7980.202710
#SBATCH --gres=gpu:a100:1
#SBATCH --constraint=a100@80g
#SBATCH -c 8
#SBATCH --mem=110G
#SBATCH -t 01:30:00
#SBATCH -o /scratch/zhang.zhiqi2/jlens/381_stage13/logs/genbattery/gpu_%x_%j.log
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=zhang.zhiqi2@northeastern.edu
# Stage 13 generation battery (EXPLORATORY, 2026-12-02) GPU worker. env: EXPS (g1,g2,...), SHARDS, MAXMIN, TRIAL (1 = g4b trial dir).
# Skips finished shards; checks WARN only; only code crashes exit non-zero.
export HF_HOME=/scratch/zhang.zhiqi2/hf HF_HUB_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
echo "$(date -Is) genbattery job $SLURM_JOB_ID on $(hostname) EXPS=${EXPS} SHARDS=${SHARDS:-all}"
nvidia-smi --query-gpu=name,memory.total --format=csv || echo "WARN nvidia-smi failed"
cd /home/zhang.zhiqi2/jlens_work/13_stage13
T0=$(date +%s)
/home/zhang.zhiqi2/conda-envs/jlens/bin/python -u genbattery.py run --exps "${EXPS}" --shards "${SHARDS:-all}" --max-minutes "${MAXMIN:-80}" ${TRIAL:+--trial}; RC=$?
echo "$(date -Is) exit $RC elapsed_s=$(( $(date +%s) - T0 ))"; exit $RC
