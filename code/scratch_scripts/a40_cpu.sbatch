#!/bin/bash
#SBATCH -J a40_cpu
#SBATCH -p short
#SBATCH --account=cs7980.202710
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 03:00:00
#SBATCH -o /scratch/zhang.zhiqi2/jlens/381_stage13/logs/a40/cpu_%x_%j.log
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=zhang.zhiqi2@northeastern.edu
# Addendum 40 CPU steps. env: CMD = freeze | precheck | analyze | freeze_precheck (ARGS passed through).
export HF_HOME=/scratch/zhang.zhiqi2/hf HF_HUB_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OMP_NUM_THREADS=8 MKL_NUM_THREADS=8
cd /home/zhang.zhiqi2/jlens_work/13_stage13
PY=/home/zhang.zhiqi2/conda-envs/jlens/bin/python
echo "$(date -Is) a40 cpu $CMD job $SLURM_JOB_ID"
if [ "$CMD" = "freeze_precheck" ]; then
  $PY -u a40_writeout.py freeze && $PY -u a40_writeout.py precheck; RC=$?
else
  $PY -u a40_writeout.py $CMD ${ARGS}; RC=$?
fi
echo "$(date -Is) exit $RC"; exit $RC
