import numpy as np
import pandas as pd

from .config import SimulationConfig
from .strategies import avellaneda_stoikov_quotes, fixed_spread_quotes, fill_probability


def run_simulation(config: SimulationConfig) -> pd.DataFrame:
    """Run one market path and return one row per simulation step."""
    config.validate()
    rng = np.random.default_rng(config.seed)
    dt_minutes = config.horizon_minutes / config.steps
    dt_years = dt_minutes / (252.0 * 390.0)
    total_years = config.horizon_minutes / (252.0 * 390.0)
    arrival_mean = config.arrival_rate_per_side * dt_minutes
    mid, inventory, cash, fees = float(config.initial_price), 0, 0.0, 0.0
    rows = []

    for step in range(config.steps + 1):
        elapsed = step * dt_minutes
        remaining = max(total_years - step * dt_years, 0.0)
        if config.strategy == "avellaneda_stoikov":
            bid, ask, reservation, half_spread = avellaneda_stoikov_quotes(
                mid, inventory, remaining, config.annual_volatility,
                config.risk_aversion, config.liquidity_parameter)
        else:
            bid, ask = fixed_spread_quotes(mid, config.fixed_half_spread)
            reservation, half_spread = mid, config.fixed_half_spread

        buy_fills = sell_fills = 0
        if step < config.steps:
            # A market buy lifts our ask, so the market maker sells one unit.
            if rng.poisson(arrival_mean) and rng.random() < fill_probability(
                    ask - mid, config.liquidity_parameter):
                if inventory > -config.max_inventory:
                    buy_fills = 1
                    inventory -= 1
                    cash += ask
                    fees += config.fee_per_fill
            # A market sell hits our bid, so the market maker buys one unit.
            if rng.poisson(arrival_mean) and rng.random() < fill_probability(
                    mid - bid, config.liquidity_parameter):
                if inventory < config.max_inventory:
                    sell_fills = 1
                    inventory += 1
                    cash -= bid
                    fees += config.fee_per_fill
            if config.annual_volatility > 0:
                z = rng.standard_normal()
                mid *= np.exp(-0.5 * config.annual_volatility**2 * dt_years
                              + config.annual_volatility * np.sqrt(dt_years) * z)

        rows.append({
            "step": step, "time_minutes": elapsed, "mid_price": mid,
            "bid": bid, "ask": ask, "reservation_price": reservation,
            "half_spread": half_spread, "inventory": inventory, "cash": cash,
            "fees": fees, "buy_fills": buy_fills, "sell_fills": sell_fills,
            "cumulative_pnl": cash + inventory * mid - fees,
        })
    return pd.DataFrame(rows)


def run_monte_carlo(config: SimulationConfig, runs: int = 100) -> pd.DataFrame:
    """Run independent paths with deterministic, distinct seeds."""
    if runs < 1:
        raise ValueError("runs must be at least one")
    results = []
    for i in range(runs):
        run_config = SimulationConfig(**{**config.__dict__, "seed": config.seed + i})
        path = run_simulation(run_config)
        pnl = path["cumulative_pnl"]
        results.append({
            "run": i + 1,
            "terminal_pnl": float(pnl.iloc[-1]),
            "max_abs_inventory": int(path["inventory"].abs().max()),
            "max_drawdown": float((pnl - pnl.cummax()).min()),
            "fills": int(path["buy_fills"].sum() + path["sell_fills"].sum()),
        })
    return pd.DataFrame(results)
