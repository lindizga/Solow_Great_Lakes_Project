"""Combine array outputs and create the before/after Solow diagrams."""
from pathlib import Path
import csv
import numpy as np
import matplotlib.pyplot as plt
from solow_model import (SAVING_RATE, ALPHA, DEPRECIATION, POPULATION_GROWTH,
                         BASE_TECHNOLOGY, TECHNOLOGY_LEVELS, steady_state, production)

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"

def read_csv(path):
    with path.open() as f:
        rows = list(csv.DictReader(f))
    return {key: np.array([float(row[key]) for row in rows]) for key in rows[0]}

def make_figures():
    FIGURES.mkdir(exist_ok=True)
    k0 = steady_state(BASE_TECHNOLOGY)
    A1 = 1.5
    k1 = steady_state(A1)
    kgrid = np.linspace(0, 1.25*k1, 500)
    f0 = production(kgrid, BASE_TECHNOLOGY)
    f1 = production(kgrid, A1)
    sf0 = SAVING_RATE*f0
    sf1 = SAVING_RATE*f1
    replacement = (DEPRECIATION+POPULATION_GROWTH)*kgrid

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 8), sharex=True)
    ax1.plot(kgrid, f0, label="Before: f(k), A=1.0", linewidth=2)
    ax1.plot(kgrid, f1, "--", label="After: f'(k), A=1.5", linewidth=2)
    ax1.set_ylabel("Output per worker, y")
    ax1.set_title("A permanent technology improvement shifts production and investment upward")
    ax1.legend(fontsize=9)
    ax1.grid(alpha=.2)

    ax2.plot(kgrid, sf0, label="Before: s f(k)", linewidth=2)
    ax2.plot(kgrid, sf1, "--", label="After: s f'(k)", linewidth=2)
    ax2.plot(kgrid, replacement, color="firebrick",
             label="Break-even investment: (δ+n)k", linewidth=2)
    inv0 = SAVING_RATE * production(k0, 1.0)
    inv1 = SAVING_RATE * production(k1, A1)
    ax2.scatter([k0, k1], [inv0, inv1], zorder=5)
    ax2.axvline(k0, color="gray", linestyle=":", alpha=.8)
    ax2.axvline(k1, color="gray", linestyle=":", alpha=.8)
    ax2.annotate(f"Before steady state\nk₀*={k0:.2f}", (k0, inv0), xytext=(-90, 20),
                 textcoords="offset points", arrowprops={"arrowstyle":"->"})
    ax2.annotate(f"After steady state\nk₁*={k1:.2f}", (k1, inv1), xytext=(15, 20),
                 textcoords="offset points", arrowprops={"arrowstyle":"->"})
    ax2.set_xlabel("Capital per worker, k")
    ax2.set_ylabel("Investment per worker")
    ax2.legend(fontsize=9)
    ax2.grid(alpha=.2)
    fig.tight_layout()
    fig.savefig(FIGURES/"solow_before_after.png", dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5.5))
    for A in (1.0, 1.25, 1.5, 1.75):
        path = RESULTS/f"scenario_A_{A:.2f}.csv"
        if not path.exists():
            continue
        data = read_csv(path)
        ax.plot(data["time"], data["capital_per_worker"], label=f"A={A:.2f}")
        ax.axhline(steady_state(A), linestyle=":", linewidth=1, alpha=.55)
    ax.set_xlabel("Years after technology change")
    ax.set_ylabel("Capital per worker, k(t)")
    ax.set_title("Capital accumulation following different technology improvements")
    ax.legend()
    ax.grid(alpha=.2)
    fig.tight_layout()
    fig.savefig(FIGURES/"capital_transition.png", dpi=200)
    plt.close(fig)

    rows = []
    for A in TECHNOLOGY_LEVELS:
        analytic = steady_state(A)
        path = RESULTS/f"scenario_A_{A:.2f}.csv"
        simulated = read_csv(path)["capital_per_worker"][-1] if path.exists() else float("nan")
        rows.append((A, analytic, simulated, abs(simulated-analytic)/analytic))
    with (RESULTS/"steady_state_validation.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["technology_A", "analytical_steady_state_k", "simulated_k_at_100_years",
                    "absolute_relative_error"])
        w.writerows(rows)
    return rows

if __name__ == "__main__":
    for row in make_figures():
        print("A, analytical k*, simulated k(100), relative error:", *row)
