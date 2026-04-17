"""Delta hedge — short perp against spot to neutralize directional exposure.

Mechanics:
    * long 1 BTC spot
    * short `hedge_ratio` BTC worth of perp
    * rebalance perp notional on the chosen cadence

PnL = (spot return) - hedge_ratio * (perp return) - costs + funding_received
If hedge_ratio = 1.0, position is fully neutral (ignoring basis/funding).
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd

from hedge_lab.costs import RealisticCosts
from hedge_lab.metrics import Result
from hedge_lab.strategies.base import HedgeStrategy


@dataclass
class DeltaHedge(HedgeStrategy):
    hedge_ratio: float = 1.0
    rebalance: str = "daily"

    def run(self, btc: pd.DataFrame, costs: RealisticCosts | None = None) -> Result:
        costs = costs or RealisticCosts()

        returns = btc["close"].pct_change().fillna(0)
        spot_return = returns
        perp_return = returns

        rebalance_freq = {"daily": "1D", "hourly": "1h", "weekly": "7D"}[self.rebalance]
        rebal_times = btc.resample(rebalance_freq).first().index
        rebal_mask = btc.index.isin(rebal_times)

        bps = 1e-4
        fee_per_rebal = self.hedge_ratio * (costs.perp_fee_bps + costs.slippage_bps) * bps
        fee_series = pd.Series(0.0, index=btc.index)
        fee_series.loc[rebal_mask] = fee_per_rebal

        funding_per_bar = costs.funding_annualized / _bars_per_year(btc.index)
        funding_series = pd.Series(self.hedge_ratio * funding_per_bar, index=btc.index)

        hedged_return = spot_return - self.hedge_ratio * perp_return - fee_series + funding_series
        equity = (1 + hedged_return).cumprod()

        trades = pd.DataFrame({
            "timestamp": btc.index[rebal_mask],
            "side": "rebalance",
            "size": self.hedge_ratio,
        })

        return Result(
            equity=equity,
            returns=hedged_return,
            trades=trades,
            meta={
                "strategy": "delta_hedge",
                "hedge_ratio": self.hedge_ratio,
                "rebalance": self.rebalance,
                "n_rebalances": int(rebal_mask.sum()),
            },
        )


def _bars_per_year(index: pd.DatetimeIndex) -> float:
    if len(index) < 2:
        return 365.0
    delta = (index[-1] - index[0]).total_seconds()
    return len(index) / (delta / (365.25 * 86_400))
