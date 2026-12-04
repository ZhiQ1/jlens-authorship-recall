#!/bin/bash
#SBATCH -J a39_tiny
#SBATCH -p short
#SBATCH --account=cs7980.202710
#SBATCH -c 4
#SBATCH --mem=48G
#SBATCH -t 01:30:00
#SBATCH -o /home/zhang.zhiqi2/jlens_work/13_stage13/logs/a39_tiny_%j.out
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=zhang.zhiqi2@northeastern.edu
export HF_HOME=/scratch/zhang.zhiqi2/hf HF_HUB_OFFLINE=1
cd /home/zhang.zhiqi2/jlens_work/13_stage13
~/conda-envs/jlens/bin/python a39_surname_first.py tiny --root /scratch/zhang.zhiqi2/jlens/381_stage13/a39_tiny_$SLURM_JOB_ID
