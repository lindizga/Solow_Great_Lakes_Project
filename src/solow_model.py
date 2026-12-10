"""Solow model with a one-time, permanent increase in technology."""
from __future__ import annotations
import csv
from pathlib import Path
import numpy as np

SAVING_RATE = 0.25
ALPHA = 0.33
DEPRECIATION = 0.05
POPULATION_GROWTH = 0.02
BASE_TECHNOLOGY = 1.0
TECHNOLOGY_LEVELS = (1.0, 1.25, 1.5, 1.75)
DT = 0.05
HORIZON = 100.0

def production(k, A, alpha=ALPHA):
    """Output per worker y = A*k**alpha."""
    k = np.asarray(k, dtype=float)
    if np.any(k < 0) or A <= 0 or not (0 < alpha < 1):
        raise ValueError("Require k >= 0, A > 0, and 0 < alpha < 1.")
    return A * np.power(k, alpha)

def steady_state(A, s=SAVING_RATE, alpha=ALPHA,
                 delta=DEPRECIATION, n=POPULATION_GROWTH):
    """Analytical steady-state capital per worker."""
    if A <= 0 or s <= 0 or delta + n <= 0 or not (0 < alpha < 1):
        raise ValueError("Parameters must satisfy A>0, s>0, delta+n>0, 0<alpha<1.")
    return (s * A / (delta + n)) ** (1.0 / (1.0 - alpha))

def simulate_transition(A_new, dt=DT, horizon=HORIZON):
    """Start at A=1 steady state, then simulate a permanent technology shock."""
    if A_new < BASE_TECHNOLOGY:
        raise ValueError("This experiment considers technology improvements A_new >= 1.")
    steps = int(round(horizon / dt))
    if steps < 1 or dt <= 0:
        raise ValueError("dt and horizon must be positive.")
    k0 = steady_state(BASE_TECHNOLOGY)
    k = np.empty(steps + 1)
    t = np.linspace(0.0, horizon, steps + 1)
    k[0] = k0
    for i in range(steps):
        dk = SAVING_RATE * production(k[i], A_new) - (DEPRECIATION + POPULATION_GROWTH) * k[i]
        k[i + 1] = k[i] + dt * dk
        if k[i + 1] < 0:
            raise RuntimeError("Numerical solution produced negative capital.")
    return t, k

def write_scenario(task_id, output_dir):
    """Run one array scenario and write a tidy CSV plus metadata row."""
    if not 0 <= task_id < len(TECHNOLOGY_LEVELS):
        raise ValueError(f"task_id must be 0..{len(TECHNOLOGY_LEVELS)-1}")
    A = TECHNOLOGY_LEVELS[task_id]
    t, k = simulate_transition(A)
    y = production(k, A)
    investment = SAVING_RATE * y
    break_even = (DEPRECIATION + POPULATION_GROWTH) * k
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"scenario_A_{A:.2f}.csv"
    with path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["time", "technology_A", "capital_per_worker", "output_per_worker",
                         "investment_per_worker", "break_even_investment"])
        writer.writerows(zip(t, np.full_like(t, A), k, y, investment, break_even))
    return path
