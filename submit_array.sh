#!/bin/bash
#SBATCH --job-name=solow_tech
#SBATCH --array=0-3
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=1G
#SBATCH --time=00:10:00
#SBATCH --output=logs/solow_%A_%a.out
#SBATCH --error=logs/solow_%A_%a.err

# This project uses a Python virtual environment created in the project directory.
# No Great Lakes module is loaded; therefore there are no module versions to record.
# Activate the environment created using the README instructions.
cd "$SLURM_SUBMIT_DIR"
source .venv/bin/activate
export PYTHONPATH="$SLURM_SUBMIT_DIR/src"
python src/run_scenario.py --output-dir results
