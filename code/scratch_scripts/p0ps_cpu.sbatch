#!/bin/bash
#SBATCH -J p0ps_cpu
#SBATCH -p short
#SBATCH --account=cs7980.202710
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 03:00:00
#SBATCH -o /scratch/zhang.zhiqi2/jlens/381_stage13/logs/p0why/cpu_%x_%j.log
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=zhang.zhiqi2@northeastern.edu
# Stage 13 p0why-probe CPU steps (EXPLORATORY). env: CMD = "tiny" (needs P0PS_ROOT; tiny dump + probe analysis on it) | "analyze" (ARGS)
export HF_HOME=/scratch/zhang.zhiqi2/hf HF_HUB_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OMP_NUM_THREADS=8 MKL_NUM_THREADS=8
cd /home/zhang.zhiqi2/jlens_work/13_stage13
PY=/home/zhang.zhiqi2/conda-envs/jlens/bin/python
echo "$(date -Is) p0ps cpu $CMD job $SLURM_JOB_ID P0PS_ROOT=${P0PS_ROOT}"
if [ "$CMD" = "tiny" ]; then
  $PY -u p0ps_resid.py tiny --shards all --npap 5 --max-minutes 60 || exit 1
  $PY -u p0ps_resid.py tiny --shards 0 --npap 5 || exit 1          # skip-if-done check: must do nothing
  if [ -n "$TINY_ANALYZE" ]; then $PY -u p0ps_probe.py --root "$P0PS_ROOT" --out "$P0PS_ROOT/summary" --tiny; RC=$?; else RC=0; fi
elif [ "$CMD" = "analyze" ]; then
  $PY -u p0ps_probe.py ${ARGS}; RC=$?
fi
echo "$(date -Is) exit $RC"; exit $RC
