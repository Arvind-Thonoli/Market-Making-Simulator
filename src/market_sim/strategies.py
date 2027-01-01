import math


def avellaneda_stoikov_quotes(mid_price, inventory, time_remaining_years,
                               annual_volatility, risk_aversion, liquidity_parameter):
    """Return bid, ask, reservation price and half-spread."""
    gamma = max(float(risk_aversion), 1e-9)
    k = max(float(liquidity_parameter), 1e-9)
    sigma2 = annual_volatility ** 2
    remaining = max(time_remaining_years, 0.0)
    reservation = mid_price - inventory * gamma * sigma2 * remaining
    half_spread = math.log1p(gamma / k) / gamma + 0.5 * gamma * sigma2 * remaining
    half_spread = max(half_spread, 1e-6)
    return reservation - half_spread, reservation + half_spread, reservation, half_spread


def fixed_spread_quotes(mid_price, half_spread):
    return mid_price - half_spread, mid_price + half_spread


def fill_probability(quote_distance, liquidity_parameter):
    """Stylised exponential probability of execution conditional on an arrival."""
    k = max(float(liquidity_parameter), 1e-9)
    return min(1.0, max(0.0, math.exp(-k * max(quote_distance, 0.0))))
