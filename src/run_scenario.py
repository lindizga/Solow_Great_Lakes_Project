"""SLURM array-task entry point."""
import argparse
import os
from pathlib import Path
from solow_model import write_scenario

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--task-id", type=int, default=None,
                        help="Override SLURM_ARRAY_TASK_ID for local smoke tests.")
    parser.add_argument("--output-dir", default="results")
    args = parser.parse_args()
    task_id = args.task_id
    if task_id is None:
        raw = os.environ.get("SLURM_ARRAY_TASK_ID")
        if raw is None:
            raise SystemExit("Set SLURM_ARRAY_TASK_ID or pass --task-id.")
        task_id = int(raw)
    result = write_scenario(task_id, Path(args.output_dir))
    print(f"Completed task {task_id}; wrote {result}")

if __name__ == "__main__":
    main()
