#!/bin/bash
#SBATCH -J a41_tiny
#SBATCH -p short
#SBATCH --account=cs7980.202710
#SBATCH -c 8
#SBATCH --mem=48G
#SBATCH -t 03:00:00
#SBATCH -o /scratch/zhang.zhiqi2/jlens/381_stage13/logs/a41/tiny_%x_%j.log
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=zhang.zhiqi2@northeastern.edu
# Addendum 41 tiny full-pipeline test (random 64-layer Qwen3-shaped model, real tokenizer, CPU), incl. skip-if-done and analysis.
export HF_HOME=/scratch/zhang.zhiqi2/hf HF_HUB_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OMP_NUM_THREADS=8 MKL_NUM_THREADS=8
cd /home/zhang.zhiqi2/jlens_work/13_stage13
echo "$(date -Is) a41 tiny job $SLURM_JOB_ID"
/home/zhang.zhiqi2/conda-envs/jlens/bin/python -u a41_tc.py tiny --root /scratch/zhang.zhiqi2/jlens/381_stage13/a41_tiny_$SLURM_JOB_ID --npap ${NPAP:-4} --max-minutes 100; RC=$?
echo "$(date -Is) exit $RC"; exit $RC
