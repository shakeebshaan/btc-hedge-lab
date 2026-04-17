"""Risk metrics — Sharpe, Sortino, drawdowns, Calmar."""
from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class Result:
    equity: pd.Series
    returns: pd.Series
    trades: pd.DataFrame
    meta: dict

    def summary(self) -> dict:
        r = self.returns.dropna()
        if len(r) == 0:
            return {}

        periods_per_year = _infer_periods(r)
        cum = (1 + r).cumprod()
        dd = cum / cum.cummax() - 1
        downside = r[r < 0]

        return {
            "total_return":   float(cum.iloc[-1] - 1),
            "cagr":           float(cum.iloc[-1] ** (periods_per_year / len(r)) - 1),
            "vol_annual":     float(r.std() * np.sqrt(periods_per_year)),
            "sharpe":         float(r.mean() / r.std() * np.sqrt(periods_per_year)) if r.std() > 0 else 0.0,
            "sortino":        float(r.mean() / downside.std() * np.sqrt(periods_per_year)) if len(downside) and downside.std() > 0 else 0.0,
            "max_dd":         float(dd.min()),
            "calmar":         float((cum.iloc[-1] ** (periods_per_year / len(r)) - 1) / abs(dd.min())) if dd.min() < 0 else np.inf,
            "hit_rate":       float((r > 0).mean()),
            "n_trades":       int(len(self.trades)),
        }


def _infer_periods(returns: pd.Series) -> int:
    if len(returns) < 2:
        return 252
    delta = returns.index[1] - returns.index[0]
    seconds = delta.total_seconds()
    if seconds <= 60:
        return 525_600
    if seconds <= 3600:
        return 8_760
    if seconds <= 86_400:
        return 365
    return 12
