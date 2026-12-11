#!/bin/bash

#SBATCH -J slurm_zebrafinch_parallel # job name
#SBATCH -p cpu_backfill # partition
#SBATCH -N 1   # number of nodes
#SBATCH --mem 64G # memory pool for all cores
#SBATCH -n 10 # number of cores
#SBATCH -t 0-01:00 # time (D-HH:MM)
#SBATCH -o std_slurm/slurm.%x.%N.%j.out # write STDOUT
#SBATCH -e std_slurm/slurm.%x.%N.%j.err # write STDERR
#SBATCH --mail-type=ALL
#SBATCH --mail-user=<name@email.com>

# Load the required modules
module use /ceph/neuroinformatics/neuroinformatics/modules/modulefiles/
module load template-builder/2024-12-02

# Set up QBATCH variables to configure parallel jobs that will be spawned by modelbuild.sh
export QBATCH_PPJ=15
export QBATCH_CHUNKSIZE=1
export QBATCH_CORES=1
export QBATCH_SYSTEM="slurm"
export QBATCH_QUEUE="cpu_backfill"
export QBATCH_MEM="150G"
export QBATCH_OPTIONS="--account=atlas-generation --mail-type=ALL --mail-user=<name@email.com> --mem 150G"

# Define atlas-forge directory, species and template names, and average type
ATLAS_DIR="/ceph/neuroinformatics/neuroinformatics/atlas-forge"
SPECIES="ZebraFinch"
TEMP_NAME="template_sym_male_res-25um_n-12_avg-trimean"
AVE_TYPE="efficient_trimean"

TEMPLATE_DIR="${ATLAS_DIR}/${SPECIES}/templates/${TEMP_NAME}/"
INITIAL_TARGET="${ATLAS_DIR}/${SPECIES}/templates/mixed_template_initial_target.nii.gz"

if [ ! -d "${TEMPLATE_DIR}" ]; then
  mkdir $TEMPLATE_DIR
  echo "Created new template directory ${TEMPLATE_DIR}"
else
  echo "Continuing work on existing template in ${TEMPLATE_DIR}"
fi

if [ ! -f "${INITIAL_TARGET}" ]; then
  echo "Error: Initial target not found"
  exit 1
fi

# log the script to the output folder for traceability
cp $0 "${TEMPLATE_DIR}slurm_configuration_script_log.txt"

# And give whole NIU group read permission
chmod g+r "${TEMPLATE_DIR}slurm_configuration_script_log.txt"

# Path to the bash script that builds the template
BUILD_SCRIPT="${ATLAS_DIR}/build_slurm.sh"

if [ ! -f $BUILD_SCRIPT ]; then
  echo "Error: ${BUILD_SCRIPT} does not exist."
  exit 1
fi

# Run the script to build the template
bash $BUILD_SCRIPT --template-dir $TEMPLATE_DIR \
  --average-type $AVE_TYPE \
  --toggle-dry-run "--no-dry-run" \
  --walltime-short "6:00:00" \
  --walltime-linear "12:00:00" \
  --walltime-nonlinear "72:00:00" \
  --initial_target $INITIAL_TARGET
