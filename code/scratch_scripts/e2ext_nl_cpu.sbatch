#!/bin/bash
#SBATCH -J e2nl_cpu
#SBATCH -p short
#SBATCH --account=cs7980.202710
#SBATCH -c 16
#SBATCH --mem=128G
#SBATCH -t 04:00:00
#SBATCH -o /scratch/zhang.zhiqi2/jlens/381_stage13/logs/e2ext/cpu_%x_%j.log
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=zhang.zhiqi2@northeastern.edu
# E2-ext nonlinear (addendum 36) CPU step, 2026-12-01. env: CMD (tiny|freeze|fit|analyze|gate|launch), EXTRA (extra args, e.g. "--stage p1 --round 1"
# or "--root DIR" for tiny). Gate = written rule in e2ext.py gate(): missing shards -> resubmit (<= 4 rounds) else next stage.
export HF_HOME=/scratch/zhang.zhiqi2/hf HF_HUB_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
echo "$(date -Is) e2ext ${CMD} ${EXTRA} job $SLURM_JOB_ID on $(hostname)"
cd /home/zhang.zhiqi2/jlens_work/13_stage13
T0=$(date +%s)
/home/zhang.zhiqi2/conda-envs/jlens/bin/python -u e2ext_nl.py ${CMD} ${EXTRA}; RC=$?
echo "$(date -Is) ${CMD} exit $RC elapsed_s=$(( $(date +%s) - T0 ))"; exit $RC
