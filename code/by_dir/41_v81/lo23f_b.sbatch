#!/bin/bash
#SBATCH -p short
#SBATCH --account=cs7980.202710
#SBATCH -c 4
#SBATCH --mem=16G
#SBATCH -t 01:00:00
#SBATCH -J v23flo
#SBATCH -o /home/zhang.zhiqi2/jlens_work/41_v81/lo23f_%j.log
#SBATCH --mail-type=FAIL
#SBATCH --mail-user=zhang.zhiqi2@northeastern.edu
set -e
O=/home/zhang.zhiqi2/jlens_work/41_v81/lo23f; mkdir -p $O
soffice -env:UserInstallation=file:///scratch/zhang.zhiqi2/lo_profile_v23f2 --headless --convert-to pdf --outdir $O "$1"
B=$(basename "$1" .pptx)
PYTHONPATH=/scratch/zhang.zhiqi2/pylib2 ~/conda-envs/jlens/bin/python - "$O/$B.pdf" "$2" <<'PY'
import sys, fitz
d = fitz.open(sys.argv[1]); print('pages', len(d))
for p in [int(x) for x in sys.argv[2].split(',')]:
    d[p-1].get_pixmap(dpi=110).save(f'/home/zhang.zhiqi2/jlens_work/41_v81/lo23f/q{p}.png')
PY
ls $O
