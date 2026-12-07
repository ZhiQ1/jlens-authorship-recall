#!/bin/bash
#SBATCH -J sm_gpu
#SBATCH -p gpu,gpu-short
#SBATCH --account=cs7980.202710
#SBATCH --gres=gpu:a100:1
#SBATCH --constraint=a100@80g
#SBATCH --exclude=d1028
#SBATCH -c 8
#SBATCH --mem=80G
#SBATCH -t 01:00:00
#SBATCH -o /scratch/zhang.zhiqi2/jlens/381_stage13/logs/secondmodel/gpu_%x_%j.log
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=zhang.zhiqi2@northeastern.edu
# X3 second model GPU worker (Qwen3-14B). env: SHARDS (0 | all | a-b), MAXMIN. Skips finished shards; checks WARN only.
export HF_HOME=/scratch/zhang.zhiqi2/hf HF_HUB_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
echo "$(date -Is) secondmodel job $SLURM_JOB_ID on $(hostname) SHARDS=${SHARDS:-0}"
nvidia-smi --query-gpu=name,memory.total --format=csv || echo "WARN nvidia-smi failed"
cd /home/zhang.zhiqi2/jlens_work/13_stage13
T0=$(date +%s)
/home/zhang.zhiqi2/conda-envs/jlens/bin/python -u secondmodel_run.py work --shards "${SHARDS:-0}" --max-minutes "${MAXMIN:-50}"; RC=$?
echo "$(date -Is) exit $RC elapsed_s=$(( $(date +%s) - T0 ))"; exit $RC
