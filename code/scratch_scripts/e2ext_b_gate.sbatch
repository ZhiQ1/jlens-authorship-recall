#!/bin/bash
#SBATCH -J e2b_gate
#SBATCH -p short
#SBATCH --account=cs7980.202710
#SBATCH -c 2
#SBATCH --mem=8G
#SBATCH -t 00:20:00
#SBATCH -o /scratch/zhang.zhiqi2/jlens/381_stage13/logs/e2ext/cpu_e2b_gate_%j.log
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=zhang.zhiqi2@northeastern.edu
# Addendum 37 gate (written rule, 2026-12-01): missing shards -> ONE resubmission round (ROUND=1) + gate again; complete -> analyze;
# still missing at ROUND=2 -> analyze on what exists is NOT run; stop (exit 1, mail).
export HF_HOME=/scratch/zhang.zhiqi2/hf HF_HUB_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
cd /home/zhang.zhiqi2/jlens_work/13_stage13; PY=/home/zhang.zhiqi2/conda-envs/jlens/bin/python; R=${ROUND:-1}
OUT=$($PY e2ext_b.py remaining); echo "$OUT"
M6=$(echo "$OUT" | awk '/^b600/{sub(/^b600 /,"");print}' | tr -d '[] ' | tr ',' '_'); MS=$(echo "$OUT" | awk '/^bsa/{sub(/^bsa /,"");print}' | tr -d '[] ' | tr ',' '_')
if [ -z "$M6" ] && [ -z "$MS" ]; then sbatch --parsable -J e2b_analyze --export=ALL,CMD=analyze,EXTRA= e2ext_b_cpu.sbatch; echo "GATE: complete -> analyze"; exit 0; fi
if [ "$R" -ge 2 ]; then echo "GATE STOP: still missing b600=[$M6] bsa=[$MS]"; exit 1; fi
IDS=""
[ -n "$M6" ] && IDS="$IDS:$(sbatch --parsable -J e2b_r600 --export=ALL,CMD=work,RUN=b600,SHARDS=$M6,MAXMIN=52 e2ext_b_gpu.sbatch)"
[ -n "$MS" ] && IDS="$IDS:$(sbatch --parsable -J e2b_rsa --export=ALL,CMD=work,RUN=bsa,SHARDS=$MS,MAXMIN=52 e2ext_b_gpu.sbatch)"
sbatch --dependency=afterany$IDS --export=ALL,ROUND=$((R+1)) e2ext_b_gate.sbatch; echo "GATE: resubmitted $IDS"
