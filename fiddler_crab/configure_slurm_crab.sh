#!/bin/bash

#SBATCH -J slurm_crab_parallel # job name
#SBATCH -p cpu_backfill  # partition
#SBATCH -N 1   # number of nodes
#SBATCH --mem 64G # memory pool for all cores
#SBATCH -n 10 # number of cores
#SBATCH -t 0-01:00 # time (D-HH:MM)
#SBATCH -o slurm.%x.%N.%j.out # write STDOUT
#SBATCH -e slurm.%x.%N.%j.err # write STDERR
#SBATCH --mail-type=ALL
#SBATCH --mail-user=<name@email.com>

# Load the required modules
module use /ceph/neuroinformatics/neuroinformatics/modules/modulefiles/
module load template-builder/2024-12-02

export QBATCH_PPJ=10
export QBATCH_CHUNKSIZE=1
export QBATCH_CORES=1
export QBATCH_SYSTEM="slurm"
export QBATCH_QUEUE="cpu_backfill"
export QBATCH_MEM="320G"
export QBATCH_OPTIONS="--mail-type=ALL --mail-user=<name@email.com> --mem=320G --requeue --time=10-00:00:00"

# Define atlas-forge directory, species and template names, and average type
ATLAS_DIR="/ceph/neuroinformatics/neuroinformatics/atlas-forge"
SPECIES="Crab"
TEMP_NAME="template_sym_res-3m_n-9_avg_trimean_ch-autofluorescence"
AVE_TYPE="efficient_trimean"

TEMPLATE_DIR="${ATLAS_DIR}/${SPECIES}/templates/${TEMP_NAME}/"
INITIAL_TARGET="${TEMPLATE_DIR}/initial_target_atl24.nii.gz"

# Verify that the working directory exists before changing directory
if [ ! -d "${TEMPLATE_DIR}" ]; then
  mkdir $TEMPLATE_DIR
  echo "Created new template directory ${TEMPLATE_DIR}"
else
  echo "Continuing work on existing template in ${TEMPLATE_DIR}"
fi

# log the script to the output folder for traceability
cp $0 "${TEMPLATE_DIR}/configure_script.txt"

# And give whole NIU group read permission
chmod g+r "${TEMPLATE_DIR}/configure_script.txt"

# Path to the bash script that builds the template
BUILD_SCRIPT="${ATLAS_DIR}/build_slurm.sh"

if [ ! -f $BUILD_SCRIPT ]; then
  echo "Error: ${BUILD_SCRIPT} does not exist."
fi

# Run the script to build the template
bash $BUILD_SCRIPT --template-dir $TEMPLATE_DIR --initial_target $INITIAL_TARGET --average-type $AVE_TYPE --toggle-dry-run "--no-dry-run" 
