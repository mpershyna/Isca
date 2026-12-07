#!/bin/bash
#SBATCH -c 8                # Number of cores (-c)
#SBATCH -t 3-00:00          # Runtime in D-HH:MM, minimum of 10 minutes
#SBATCH -n 2
#SBATCH --nodes=2
#SBATCH --mem=100000           # Memory pool for all cores (see also --mem-per-cpu)
#SBATCH -o slurm_output/myoutput_%j.out  # File to which STDOUT will be written, %j inserts jobid
#SBATCH -e slurm_output/myerrors_%j.err  # File to which STDERR will be written, %j inserts jobid
#SBATCH --mail-type=BEGIN,END,FAIL
#SBATCH --mail-user=mpershyna@g.harvard.edu
#SBATCH --account=mccoll_lab

python held_suarez_test_case.py
