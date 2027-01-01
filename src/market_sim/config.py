from dataclasses import dataclass


@dataclass(frozen=True)
class SimulationConfig:
    initial_price: float = 100.0
    annual_volatility: float = 0.20
    horizon_minutes: int = 60
    steps: int = 600
    arrival_rate_per_side: float = 2.0
    risk_aversion: float = 0.10
    liquidity_parameter: float = 1.5
    fixed_half_spread: float = 0.10
    max_inventory: int = 20
    fee_per_fill: float = 0.005
    strategy: str = "avellaneda_stoikov"
    seed: int = 42

    def validate(self) -> None:
        if self.initial_price <= 0:
            raise ValueError("initial_price must be positive")
        if self.annual_volatility < 0 or self.arrival_rate_per_side < 0:
            raise ValueError("volatility and arrival rate cannot be negative")
        if self.horizon_minutes <= 0 or self.steps <= 0:
            raise ValueError("horizon_minutes and steps must be positive")
        if self.risk_aversion <= 0 or self.liquidity_parameter <= 0:
            raise ValueError("risk_aversion and liquidity_parameter must be positive")
        if self.fixed_half_spread < 0 or self.max_inventory < 1 or self.fee_per_fill < 0:
            raise ValueError("spread/fees must be non-negative and max_inventory at least one")
        if self.strategy not in {"avellaneda_stoikov", "fixed_spread"}:
            raise ValueError("Unknown strategy")
