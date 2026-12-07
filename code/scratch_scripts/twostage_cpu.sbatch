#!/bin/bash
#SBATCH -J twostage_cpu
#SBATCH -p short
#SBATCH --account=cs7980.202710
#SBATCH -c 8
#SBATCH --mem=48G
#SBATCH -t 02:00:00
#SBATCH -o /scratch/zhang.zhiqi2/jlens/381_stage13/logs/twostage/cpu_%x_%j.log
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=zhang.zhiqi2@northeastern.edu
# twostage (X4, exploratory) CPU steps. env MODE = precheck | tiny | analyze (default precheck then tiny).
export HF_HOME=/scratch/zhang.zhiqi2/hf HF_HUB_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OMP_NUM_THREADS=8 MKL_NUM_THREADS=8
cd /home/zhang.zhiqi2/jlens_work/13_stage13
PY=/home/zhang.zhiqi2/conda-envs/jlens/bin/python
echo "$(date -Is) twostage cpu job $SLURM_JOB_ID MODE=${MODE:-precheck_tiny}"
case "${MODE:-precheck_tiny}" in
  precheck) $PY -u twostage_run.py precheck; RC=$? ;;
  tiny) $PY -u twostage_run.py tiny --root /scratch/zhang.zhiqi2/jlens/381_stage13/twostage_tiny_$SLURM_JOB_ID --npap ${NPAP:-4} --max-minutes 90; RC=$? ;;
  analyze) $PY -u twostage_analyze.py; RC=$? ;;
  *) $PY -u twostage_run.py precheck && $PY -u twostage_run.py tiny --root /scratch/zhang.zhiqi2/jlens/381_stage13/twostage_tiny_$SLURM_JOB_ID --npap ${NPAP:-4} --max-minutes 90; RC=$? ;;
esac
echo "$(date -Is) exit $RC"; exit $RC
