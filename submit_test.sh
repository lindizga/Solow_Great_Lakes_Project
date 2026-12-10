#!/bin/bash
#SBATCH --job-name=solow_test
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=1G
#SBATCH --time=00:05:00
#SBATCH --output=logs/test_%j.out
#SBATCH --error=logs/test_%j.err
cd "$SLURM_SUBMIT_DIR"
source .venv/bin/activate
export PYTHONPATH="$SLURM_SUBMIT_DIR/src"
pytest -q
python src/run_scenario.py --task-id 0 --output-dir results_test
