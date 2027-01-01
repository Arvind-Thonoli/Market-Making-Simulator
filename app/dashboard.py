import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import matplotlib.pyplot as plt
import streamlit as st
from market_sim import SimulationConfig, run_simulation, run_monte_carlo

st.title("Market-Making Simulator")
st.sidebar.markdown(
    "Created by Arvind Thonoli  |   [LinkedIn](https://www.linkedin.com/in/arvind-bijulal/)"
)

st.set_page_config(page_title="Market-Making Simulator", page_icon="📈", layout="wide")
st.title("Market-Making Simulator")
st.caption("Explore inventory-aware quoting, order arrivals, executions and mark-to-market P&L.")

with st.sidebar:
    st.header("Market assumptions")
    initial = st.number_input("Initial mid-price", min_value=1.0, value=100.0, step=1.0)
    vol = st.slider("Annualised volatility", 0.0, 1.5, 0.20, 0.01)
    horizon = st.slider("Horizon (minutes)", 5, 240, 60, 5)
    steps = st.slider("Simulation steps", 100, 2400, 600, 100)
    arrivals = st.slider("Order arrivals per side / minute", 0.0, 20.0, 2.0, 0.25)
    st.header("Market-maker parameters")
    strategy_label = st.selectbox("Strategy", ["Avellaneda–Stoikov", "Fixed spread"])
    strategy = "avellaneda_stoikov" if strategy_label == "Avellaneda–Stoikov" else "fixed_spread"
    gamma = st.slider("Risk aversion (γ)", 0.01, 2.0, 0.10, 0.01)
    k = st.slider("Liquidity parameter (k)", 0.1, 10.0, 1.5, 0.1)
    fixed = st.slider("Fixed half-spread", 0.01, 2.0, 0.10, 0.01)
    max_inv = st.slider("Maximum absolute inventory", 1, 100, 20)
    fee = st.number_input("Fee per fill", min_value=0.0, value=0.005, step=0.001, format="%.3f")
    seed = st.number_input("Random seed", min_value=0, value=42, step=1)
    runs = st.slider("Monte Carlo runs", 10, 500, 100, 10)

cfg = SimulationConfig(initial_price=initial, annual_volatility=vol,
    horizon_minutes=horizon, steps=steps, arrival_rate_per_side=arrivals,
    risk_aversion=gamma, liquidity_parameter=k, fixed_half_spread=fixed,
    max_inventory=max_inv, fee_per_fill=fee, strategy=strategy, seed=int(seed))

if st.button("Run simulation", type="primary"):
    with st.spinner("Running simulation and Monte Carlo paths..."):
        st.session_state.path = run_simulation(cfg)
        st.session_state.mc = run_monte_carlo(cfg, runs)

if "path" not in st.session_state:
    st.info("Set the parameters in the sidebar and select **Run simulation**.")
    st.markdown("The model simulates a stochastic mid-price, Poisson market-order arrivals, a market maker's quotes, inventory changes, cash, fees and mark-to-market P&L.")
    st.stop()

path, mc = st.session_state.path, st.session_state.mc
pnl = float(path.cumulative_pnl.iloc[-1])
fills = int(path.buy_fills.sum() + path.sell_fills.sum())
a, b, c, d = st.columns(4)
a.metric("Terminal P&L", f"{pnl:,.3f}")
b.metric("Total fills", str(fills))
c.metric("Ending inventory", str(int(path.inventory.iloc[-1])))
d.metric("Maximum |inventory|", str(int(path.inventory.abs().max())))

t1, t2, t3 = st.tabs(["Market path", "Risk and P&L", "Monte Carlo"])
with t1:
    st.subheader("Mid-price and quotes")
    fig, ax = plt.subplots(figsize=(11, 4))
    ax.plot(path.time_minutes, path.mid_price, label="Mid-price", linewidth=1.7)
    ax.plot(path.time_minutes, path.bid, label="Bid", alpha=.8)
    ax.plot(path.time_minutes, path.ask, label="Ask", alpha=.8)
    ax.set(xlabel="Time (minutes)", ylabel="Price")
    ax.grid(alpha=.25); ax.legend(); st.pyplot(fig); plt.close(fig)
    st.subheader("Latest simulation observations")
    st.dataframe(path.tail(20), use_container_width=True, hide_index=True)
with t2:
    left, right = st.columns(2)
    with left:
        st.subheader("Inventory")
        fig, ax = plt.subplots(figsize=(7, 3.5))
        ax.plot(path.time_minutes, path.inventory)
        ax.axhline(max_inv, linestyle="--", alpha=.5); ax.axhline(-max_inv, linestyle="--", alpha=.5)
        ax.set(xlabel="Time (minutes)", ylabel="Units"); ax.grid(alpha=.25)
        st.pyplot(fig); plt.close(fig)
    with right:
        st.subheader("Cumulative mark-to-market P&L")
        fig, ax = plt.subplots(figsize=(7, 3.5))
        ax.plot(path.time_minutes, path.cumulative_pnl); ax.axhline(0, linestyle="--", alpha=.5)
        ax.set(xlabel="Time (minutes)", ylabel="P&L"); ax.grid(alpha=.25)
        st.pyplot(fig); plt.close(fig)
    st.caption("P&L = cash + inventory × mid-price − accumulated fees.")
with t3:
    st.subheader(f"Terminal P&L across {runs} independent simulations")
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.hist(mc.terminal_pnl, bins=25, edgecolor="black", alpha=.75)
    ax.axvline(mc.terminal_pnl.mean(), linestyle="--", label=f"Mean: {mc.terminal_pnl.mean():.3f}")
    ax.axvline(mc.terminal_pnl.median(), linestyle=":", label=f"Median: {mc.terminal_pnl.median():.3f}")
    ax.set(xlabel="Terminal P&L", ylabel="Frequency"); ax.legend(); ax.grid(alpha=.2)
    st.pyplot(fig); plt.close(fig)
    st.subheader("Monte Carlo summary")
    st.dataframe(mc[["terminal_pnl", "max_abs_inventory", "max_drawdown", "fills"]].describe().T,
                 use_container_width=True)
    st.download_button("Download Monte Carlo results (CSV)", mc.to_csv(index=False).encode(),
                       "market_making_monte_carlo.csv", "text/csv")

st.warning("Stylised model limitations: no queue priority, latency, market impact, hidden liquidity or endogenous order flow. Outputs are conditional on assumptions, not trading-performance forecasts.")
