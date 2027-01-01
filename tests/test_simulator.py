import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from market_sim import SimulationConfig, run_simulation
from market_sim.strategies import avellaneda_stoikov_quotes, fill_probability


def test_quotes_are_ordered():
    bid, ask, reservation, spread = avellaneda_stoikov_quotes(100, 0, .001, .2, .1, 1.5)
    assert bid < reservation < ask and spread > 0


def test_long_inventory_reduces_reservation_price():
    flat = avellaneda_stoikov_quotes(100, 0, .001, .2, .5, 1.5)[2]
    long = avellaneda_stoikov_quotes(100, 10, .001, .2, .5, 1.5)[2]
    assert long < flat


def test_fill_probability_falls_with_distance():
    assert fill_probability(.1, 1.5) > fill_probability(.5, 1.5)


def test_simulation_reproducible():
    cfg = SimulationConfig(steps=100, seed=123)
    assert run_simulation(cfg).equals(run_simulation(cfg))


def test_inventory_respects_limit():
    path = run_simulation(SimulationConfig(steps=500, max_inventory=3, arrival_rate_per_side=20))
    assert path.inventory.abs().max() <= 3
