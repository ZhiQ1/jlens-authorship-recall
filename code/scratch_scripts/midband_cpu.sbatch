#!/bin/bash
#SBATCH -p short
#SBATCH --account=cs7980.202710
#SBATCH -c 16
#SBATCH --mem=60G
#SBATCH -t 02:00:00
#SBATCH -J midband
#SBATCH -o /scratch/zhang.zhiqi2/jlens/381_stage13/logs/midband_%j.out
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=zhang.zhiqi2@northeastern.edu
# EXPLORATORY midband write-out (CPU). Args passed through, e.g. --shards 0 --nb 100 --out DIR
export HF_HOME=/scratch/zhang.zhiqi2/hf HF_HUB_OFFLINE=1 OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK
cd ~/jlens_work/13_stage13
~/conda-envs/jlens/bin/python midband_writeout.py "$@"
