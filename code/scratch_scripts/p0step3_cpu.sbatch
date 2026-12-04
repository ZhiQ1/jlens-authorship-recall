#!/bin/bash
#SBATCH -J p0s3_cpu
#SBATCH -p short
#SBATCH --account=cs7980.202710
#SBATCH -c 4
#SBATCH --mem=48G
#SBATCH -t 01:30:00
#SBATCH -o /scratch/zhang.zhiqi2/jlens/381_stage13/logs/p0step3/cpu_%x_%j.log
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=zhang.zhiqi2@northeastern.edu
# Stage 13 p0why step 3 CPU steps (EXPLORATORY). env: CMD = config | tiny | analyze ; tiny needs P0S3_ROOT (and TINY_OUT for its analysis).
export HF_HOME=/scratch/zhang.zhiqi2/hf HF_HUB_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
cd /home/zhang.zhiqi2/jlens_work/13_stage13
PY=/home/zhang.zhiqi2/conda-envs/jlens/bin/python
echo "$(date -Is) p0s3 cpu $CMD job $SLURM_JOB_ID P0S3_ROOT=${P0S3_ROOT}"
if [ "$CMD" = "tiny" ]; then
  $PY -u p0step3.py config || exit 1
  $PY -u p0step3.py tiny --shards 0,1 --npap 6 --max-minutes 70 || exit 1
  mkdir -p "$TINY_OUT"; $PY -u p0step3.py analyze --root "$P0S3_ROOT" --out "$TINY_OUT"; RC=$?
elif [ "$CMD" = "analyze" ]; then
  $PY -u p0step3.py analyze; RC=$?
else
  $PY -u p0step3.py $CMD; RC=$?
fi
echo "$(date -Is) exit $RC"; exit $RC
