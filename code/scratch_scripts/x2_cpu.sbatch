#!/bin/bash
#SBATCH -J x2_cpu
#SBATCH -p short
#SBATCH --account=cs7980.202710
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 01:30:00
#SBATCH -o /scratch/zhang.zhiqi2/jlens/381_stage13/logs/x2key/cpu_%x_%j.log
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=zhang.zhiqi2@northeastern.edu
# [Stage 13 . X2 band key] CPU steps. env: CMD = precheck_tiny | precheck | tiny | analyze  (NPAP for tiny).
export HF_HOME=/scratch/zhang.zhiqi2/hf HF_HUB_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OMP_NUM_THREADS=8 MKL_NUM_THREADS=8
cd /home/zhang.zhiqi2/jlens_work/13_stage13
PY=/home/zhang.zhiqi2/conda-envs/jlens/bin/python
echo "$(date -Is) x2 cpu $CMD job $SLURM_JOB_ID"
if [ "$CMD" = "precheck_tiny" ]; then
  $PY -u x2_bandkey.py precheck && $PY -u x2_bandkey.py tiny --root /scratch/zhang.zhiqi2/jlens/381_stage13/x2key_tiny_$SLURM_JOB_ID --npap ${NPAP:-3} --max-minutes 60; RC=$?
elif [ "$CMD" = "tiny" ]; then
  $PY -u x2_bandkey.py tiny --root /scratch/zhang.zhiqi2/jlens/381_stage13/x2key_tiny_$SLURM_JOB_ID --npap ${NPAP:-3} --max-minutes 60; RC=$?
else
  $PY -u x2_bandkey.py $CMD; RC=$?
fi
echo "$(date -Is) exit $RC"; exit $RC
