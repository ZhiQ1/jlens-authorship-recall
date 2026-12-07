#!/bin/bash
#SBATCH -J kvn_gpu
#SBATCH -p gpu,gpu-short
#SBATCH --account=cs7980.202710
#SBATCH --gres=gpu:a100:1
#SBATCH --constraint=a100@80g
#SBATCH --exclude=d1028
#SBATCH -c 8
#SBATCH --mem=110G
#SBATCH -t 00:40:00
#SBATCH -o /scratch/zhang.zhiqi2/jlens/381_stage13/logs/keyvsname/gpu_%x_%j.log
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=zhang.zhiqi2@northeastern.edu
# [Stage 13 . keyvsname] GPU work. env: RUNS (b600_bsa | b600 | bsa), SHARDS (0 | all | 0_1 ...), MAXMIN, CHUNK. Skip-if-done; checks WARN only.
export HF_HOME=/scratch/zhang.zhiqi2/hf HF_HUB_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
echo "$(date -Is) kvn job $SLURM_JOB_ID on $(hostname) RUNS=${RUNS:-b600_bsa} SHARDS=${SHARDS:-0}"
nvidia-smi --query-gpu=name,memory.total --format=csv || echo "WARN nvidia-smi failed"
cd /home/zhang.zhiqi2/jlens_work/13_stage13
T0=$(date +%s)
/home/zhang.zhiqi2/conda-envs/jlens/bin/python -u keyvsname_run.py work --run "${RUNS:-b600_bsa}" --shards "${SHARDS:-0}" --max-minutes "${MAXMIN:-30}" --chunk "${CHUNK:-28}"; RC=$?
nvidia-smi --query-gpu=memory.used --format=csv || true
echo "$(date -Is) exit $RC elapsed_s=$(( $(date +%s) - T0 ))"; exit $RC
