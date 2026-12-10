# Technology, Capital Accumulation, and the Solow Growth Model

## Research question
How does a permanent improvement in total factor productivity affect output, investment, and the steady-state level of capital per worker in the Solow growth model?

## What the program calculates
The model uses a Cobb-Douglas production function in per-worker terms:

`y = A * k**alpha`

Capital evolves according to:

`dk/dt = s*A*k**alpha - (delta+n)*k`

The economy begins at the analytical steady state for `A=1.0`. At time zero, technology permanently rises to the scenario value. The simulation uses explicit Euler time steps (`dt=0.05`) over 100 model years. Four independent array tasks run `A = 1.00, 1.25, 1.50, 1.75`.

The model holds the saving rate, capital share, depreciation rate, and population growth rate fixed:
- saving rate `s=0.25`
- capital share `alpha=0.33`
- depreciation `delta=0.05`
- population growth `n=0.02`

The analytical steady state is `k* = (s*A/(delta+n))**(1/(1-alpha))`.

## Environment
On Great Lakes, from the project directory, create a virtual environment (one-time setup):
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```
The `environment.yml` provides a Conda alternative:
```bash
conda env create -f environment.yml
conda activate solow-technology
```
This batch workflow does not load a Great Lakes software module; it uses the project-local `.venv`. If you choose a site-provided Python module instead, first check available versions with `module spider python`, then record the exact module load command in both this README and the batch script.

## Tests and validation
Run unit tests:
```bash
source .venv/bin/activate
PYTHONPATH=src pytest -q
```
The tests check a known production-function value, verify that the analytical steady state has zero net investment, confirm that higher technology raises steady-state capital, and check that the simulated transition moves toward the new steady state.

Scientific validation compares the simulated capital after 100 years with the closed-form steady state. `src/make_figures.py` writes `results/steady_state_validation.csv`, including relative errors. A smaller time step can be used as an additional convergence check by changing `DT` in `src/solow_model.py` and comparing the final simulated values.

## Great Lakes test and production submissions
Create the output folders (they are included in the repository):
```bash
mkdir -p logs results
```
Submit a small test job first:
```bash
sbatch submit_test.sh
```
Check its status and resource use:
```bash
squeue -u "$USER"
sacct -j JOBID --format=JobID,JobName,State,Elapsed,AllocCPUS,MaxRSS
seff JOBID
```
Replace `JOBID` with the job number returned by `sbatch`. If the test succeeds, submit the four-scenario array:
```bash
sbatch submit_array.sh
```
Each array task uses `SLURM_ARRAY_TASK_ID` to select one technology value and writes a separate CSV file. The array requests one node, one CPU, 1 GB memory, and 10 minutes per task. This small, serial workload does not need multiple nodes or GPUs; the array runs independent scenarios concurrently when resources are available.

After all four tasks finish, generate figures and the validation table on a compute node via a batch job, or in an approved interactive compute allocation. For example, create `submit_analysis.sh` with the same small CPU/memory/time requests and run:
```bash
python src/make_figures.py
```
Do not run the simulation or figure-generation workload on a login node. Submit all computational scripts through Slurm.

## Results
The main figures are:
- `figures/solow_before_after.png`: production, saving/investment, break-even investment, and the two steady states.
- `figures/capital_transition.png`: capital per worker over time for the four technology scenarios.
- `results/steady_state_validation.csv`: analytical and simulated steady-state comparison.

## Interpretation and limitations
A higher `A` shifts `y=A*k^alpha` upward. With a fixed saving rate, `s*y` also shifts upward. At the old capital stock, investment exceeds break-even investment, so capital per worker rises. Accumulation slows as diminishing returns reduce the marginal product of capital, until investment again equals break-even investment at a higher `k*`.

This is a stylized deterministic model. It assumes a permanent, instantaneous technology improvement, a constant saving rate, constant depreciation and population growth, and no uncertainty, labor-market frictions, adjustment costs, or endogenous innovation. It models a technology-level increase, not ongoing labor-augmenting technical progress. Under ongoing technical progress, the standard Solow model is usually expressed in effective-worker units, and the steady state of capital per effective worker has a different interpretation.

## Resource recommendation
For this small four-scenario model, one CPU and 1 GB RAM per array task should be more than sufficient. Use `seff` and `sacct` after the Great Lakes test and production run, then reduce or retain the requested time and memory based on measured peak use. A much larger parameter sweep can increase the array size while keeping one CPU per independent scenario; limit simultaneous tasks if needed with an array throttle such as `--array=0-99%10`.

## Sources and assistance
- Solow growth model concepts and the user-provided Figure 5 (technology improvement diagram) supplied by the project author.
- University of Michigan Advanced Research Computing, [Great Lakes documentation](https://its.umich.edu/advanced-research-computing/high-performance-computing/great-lakes/documentation) and [Slurm User Guide](https://documentation.its.umich.edu/arc-hpc/slurm-user-guide).
- Code structure, test suggestions, explanations, and document drafting were prepared with assistance from OpenAI ChatGPT. The author should review, understand, and disclose AI assistance according to course policy.
