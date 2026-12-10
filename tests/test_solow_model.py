import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import numpy as np
import pytest
from solow_model import production, steady_state, simulate_transition

def test_production_function_matches_known_value():
    assert production(4.0, 2.0, alpha=0.5) == pytest.approx(4.0)

def test_steady_state_satisfies_zero_net_investment():
    A, s, alpha, delta, n = 1.5, 0.25, 0.33, 0.05, 0.02
    k_star = steady_state(A, s, alpha, delta, n)
    net_investment = s * production(k_star, A, alpha) - (delta+n)*k_star
    assert net_investment == pytest.approx(0.0, abs=1e-10)

def test_higher_technology_raises_steady_state_capital():
    assert steady_state(1.5) > steady_state(1.0)

def test_transition_moves_toward_higher_steady_state():
    t, k = simulate_transition(1.5, dt=0.05, horizon=100)
    assert len(t) == len(k)
    assert k[-1] > k[0]
    assert k[-1] < steady_state(1.5) + 1e-3
