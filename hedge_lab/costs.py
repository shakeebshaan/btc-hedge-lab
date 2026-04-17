"""Cost models — fees, slippage, funding. Realistic crypto defaults."""
from dataclasses import dataclass


@dataclass(frozen=True)
class RealisticCosts:
    """Conservative cost assumptions for BTC spot + perpetuals on major venues.

    Defaults reflect typical retail + small-prop experience on Binance-class venues.
    """

    spot_fee_bps: float = 5.0       # 0.05% maker/taker
    perp_fee_bps: float = 4.0       # 0.04% taker on perps
    slippage_bps: float = 2.0       # effective slippage on market orders
    funding_annualized: float = 0.0 # override if simulating specific funding regime


@dataclass(frozen=True)
class ZeroCosts:
    """For sanity checks. Do not use for real analysis."""

    spot_fee_bps: float = 0.0
    perp_fee_bps: float = 0.0
    slippage_bps: float = 0.0
    funding_annualized: float = 0.0


def round_trip_cost_bps(costs: RealisticCosts, instrument: str = "spot") -> float:
    """Round-trip cost (entry + exit) in basis points."""
    fee = costs.spot_fee_bps if instrument == "spot" else costs.perp_fee_bps
    return 2 * (fee + costs.slippage_bps)
