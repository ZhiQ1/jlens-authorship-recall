#!/bin/bash
#SBATCH -J p0s3_gpu
#SBATCH -p gpu,gpu-short
#SBATCH --account=cs7980.202710
#SBATCH --gres=gpu:a100:1
#SBATCH --constraint=a100@80g
#SBATCH -c 8
#SBATCH --mem=110G
#SBATCH -t 01:00:00
#SBATCH -o /scratch/zhang.zhiqi2/jlens/381_stage13/logs/p0step3/gpu_%x_%j.log
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=zhang.zhiqi2@northeastern.edu
# Stage 13 p0why step 3 intervention at P0 (EXPLORATORY). env: SHARDS (0 or 1-23), MAXMIN. Skips finished shards; checks WARN only.
export HF_HOME=/scratch/zhang.zhiqi2/hf HF_HUB_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
echo "$(date -Is) p0step3 job $SLURM_JOB_ID on $(hostname) SHARDS=${SHARDS:-all}"
nvidia-smi --query-gpu=name,memory.total --format=csv || echo "WARN nvidia-smi failed"
cd /home/zhang.zhiqi2/jlens_work/13_stage13
T0=$(date +%s)
/home/zhang.zhiqi2/conda-envs/jlens/bin/python -u p0step3.py run --shards "${SHARDS:-all}" --max-minutes "${MAXMIN:-50}"; RC=$?
echo "$(date -Is) exit $RC elapsed_s=$(( $(date +%s) - T0 ))"; exit $RC
