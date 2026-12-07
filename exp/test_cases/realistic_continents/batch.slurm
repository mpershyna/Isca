#!/bin/bash
#SBATCH -c 1                # Number of cores (-c)
#SBATCH -t 1-00:00          # Runtime in D-HH:MM, minimum of 10 minutes
#SBATCH -n 1
#SBATCH --mem=20000           # Memory pool for all cores (see also --mem-per-cpu)
#SBATCH -o slurm_output/myoutput_%j.out  # File to which STDOUT will be written, %j inserts jobid
#SBATCH -e slurm_output/myerrors_%j.err  # File to which STDERR will be written, %j inserts jobid
#SBATCH --mail-type=BEGIN,END,FAIL
#SBATCH --mail-user=mpershyna@g.harvard.edu
#SBATCH --account=mccoll_lab
#SBATCH -p huce_cascade

namelist="namelist_basefile_modified.nml"
pyfile="realistic_continents_variable_qflux_modified.py"

declare -a CO2values=(300 360 420 480)

regions=("equatorial" "midlatitude" "polar")

#for region in "${regions[@]}"; do
for N in {0..10}; do
  gap="GapWidth${N}"
  #gap="$region"
  landfile="INPUT/${gap}_land.nc"
  landfile_py="${gap}_land.nc"
  sed -i -E "s|^([[:space:]]*land_file_name *= *')[^']*(')|\1${landfile}\2|" "$namelist"

  sed -i -E \
  "s|(land_masks/)(ConstAreaConstNumGaps/)?[^/']*(_land\.nc)|\1\2\3|;\
  s|(land_masks/)(ConstAreaConstNumGaps/)?_land\.nc|\1${gap}_land.nc|" \
  "$pyfile"


  for CO2 in "${CO2values[@]}"; do
    #if [[ "$N" -ne 3 || "$CO2" -ne 360 ]]; then
    #  continue
    #fi
    sed -i -E \
      "s|^([[:space:]]*co2ppmv *= *).*,|\1${CO2},|" \
      "$namelist"
    sed -i -E \
      "s|('realistic_continents_qflux_modified_)[^']*(')|\1${gap}_co2${CO2}\2|" \
      "$pyfile"

    last_job=$(sbatch submit.slurm | awk '{print $4}')
    echo "Submitted job $last_job for iteration $N"

    status="PENDING"

    while [[ "$status" == "PENDING" ]]; do
      sleep 10
      status=$(squeue -h -j "$last_job" -o "%T")
    done

    echo "Job $last_job has started: status = $status"
    sleep 180
  done
done
