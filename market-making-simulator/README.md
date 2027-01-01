# Market-Making Simulator

An educational, event-driven market-making simulator with an interactive Streamlit dashboard. It compares an inventory-aware Avellaneda–Stoikov-style strategy with a fixed-spread benchmark.

> Research/education project only. This is a stylised simulation, not a live trading system, investment recommendation or evidence of a profitable strategy.

## Features
- Simulated mid-price following geometric Brownian motion.
- Poisson buy- and sell-market-order arrivals.
- Inventory-aware reservation price and spread.
- Fixed-spread benchmark.
- Inventory limits and per-fill fees.
- Configurable volatility, order arrivals, risk aversion, liquidity, horizon and seed.
- Monte Carlo terminal P&L distributions and risk metrics.
- Dashboard charts for quotes, inventory and P&L.

## Quick start
Python 3.10+ recommended.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app/dashboard.py
```

## Model overview
The mid-price follows `dS = sigma * S * dW`. The inventory-aware strategy uses the common finite-horizon approximation:

`reservation_price = mid_price - inventory * gamma * sigma^2 * time_remaining`

`half_spread = log(1 + gamma/k) / gamma + 0.5 * gamma * sigma^2 * time_remaining`

Here `gamma` is risk aversion and `k` controls execution sensitivity to quote distance. Market-order arrivals are Poisson and fill probability declines exponentially with quote distance. This is a deliberately simplified model: it does not include queue priority, hidden liquidity, latency, market impact or correlated informed flow.

## Repository layout
```text
app/dashboard.py
src/market_sim/{config.py,strategies.py,simulator.py}
tests/test_simulator.py
requirements.txt
README.md
```

## Interpretation
Compare strategies using the same assumptions and multiple random seeds. Inspect P&L distributions, inventory exposure, drawdown, fill rate and fees rather than relying only on mean P&L. Results are conditional on the model assumptions and are not trading-performance forecasts.

## Extensions
1. Add queue priority and a limit-order-book depth model.
2. Add informed order flow and quantify adverse selection.
3. Add market impact and correlated arrivals.
4. Add walk-forward parameter selection and out-of-sample evaluation.
5. Profile the engine before optimising performance or porting components to C++.
