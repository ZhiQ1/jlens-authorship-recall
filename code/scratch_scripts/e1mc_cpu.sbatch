#!/bin/bash
#SBATCH -J e1mc_cpu
#SBATCH -p short
#SBATCH --account=cs7980.202710
#SBATCH -c 16
#SBATCH --mem=64G
#SBATCH -t 06:00:00
#SBATCH -o /scratch/zhang.zhiqi2/jlens/381_stage13/logs/e1mc/cpu_%x_%j.log
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=zhang.zhiqi2@northeastern.edu
# E1 inside the MC prompt (Stage 13), CPU step, 2026-12-01. env: CMD (build|tiny|gate|launch|probe|analyze), EXTRA (e.g. "--round 2", "--root DIR").
# Gate = written rule in e1mc.py gate(): missing shards -> resubmit (<= 4 rounds) else probe -> analyze.
export HF_HOME=/scratch/zhang.zhiqi2/hf HF_HUB_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
echo "$(date -Is) e1mc ${CMD} ${EXTRA} job $SLURM_JOB_ID on $(hostname)"
cd /home/zhang.zhiqi2/jlens_work/13_stage13
T0=$(date +%s)
/home/zhang.zhiqi2/conda-envs/jlens/bin/python -u e1mc.py ${CMD} ${EXTRA}; RC=$?
echo "$(date -Is) ${CMD} exit $RC elapsed_s=$(( $(date +%s) - T0 ))"; exit $RC
