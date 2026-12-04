#!/bin/bash
#SBATCH -J gb_cpu
#SBATCH -p short
#SBATCH --account=cs7980.202710
#SBATCH -c 4
#SBATCH --mem=48G
#SBATCH -t 02:00:00
#SBATCH -o /scratch/zhang.zhiqi2/jlens/381_stage13/logs/genbattery/cpu_%x_%j.log
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=zhang.zhiqi2@northeastern.edu
# Stage 13 generation battery CPU steps (EXPLORATORY). env: CMD = "prep" | "tiny" | "analyze"; for tiny GB_ROOT must be set.
export HF_HOME=/scratch/zhang.zhiqi2/hf HF_HUB_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
cd /home/zhang.zhiqi2/jlens_work/13_stage13
echo "$(date -Is) gb cpu $CMD job $SLURM_JOB_ID GB_ROOT=${GB_ROOT}"
if [ "$CMD" = "tiny" ]; then
  /home/zhang.zhiqi2/conda-envs/jlens/bin/python -u genbattery.py prep || exit 1

  /home/zhang.zhiqi2/conda-envs/jlens/bin/python -u genbattery.py tiny --exps g1,g2,g3b,g4b,g5,g6x --shards 0 --max-minutes 100; RC=$?
elif [ "$CMD" = "analyze" ]; then
  /home/zhang.zhiqi2/conda-envs/jlens/bin/python -u genbattery_analyze.py ${ARGS}; RC=$?
else
  /home/zhang.zhiqi2/conda-envs/jlens/bin/python -u genbattery.py $CMD; RC=$?
fi
echo "$(date -Is) exit $RC"; exit $RC
