#!/bin/bash
#SBATCH -J sm_cpu
#SBATCH -p short
#SBATCH --account=cs7980.202710
#SBATCH -c 8
#SBATCH --mem=48G
#SBATCH -t 03:00:00
#SBATCH -o /scratch/zhang.zhiqi2/jlens/381_stage13/logs/secondmodel/cpu_%x_%j.log
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=zhang.zhiqi2@northeastern.edu
# X3 second model CPU steps. env CMD = precheck_tiny | analyze
export HF_HOME=/scratch/zhang.zhiqi2/hf HF_HUB_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OMP_NUM_THREADS=8 MKL_NUM_THREADS=8
cd /home/zhang.zhiqi2/jlens_work/13_stage13
PY=/home/zhang.zhiqi2/conda-envs/jlens/bin/python
echo "$(date -Is) secondmodel cpu $CMD job $SLURM_JOB_ID"
if [ "$CMD" = "precheck_tiny" ]; then
  $PY -u secondmodel_run.py precheck && $PY -u secondmodel_run.py tiny --root /scratch/zhang.zhiqi2/jlens/381_stage13/secondmodel_tiny_$SLURM_JOB_ID --npap 5 --max-minutes 100; RC=$?
else
  $PY -u secondmodel_analyze.py; RC=$?
fi
echo "$(date -Is) exit $RC"; exit $RC
