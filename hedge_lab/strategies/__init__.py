"""Hedging strategy implementations."""
from hedge_lab.strategies.base import HedgeStrategy
from hedge_lab.strategies.delta_hedge import DeltaHedge

__all__ = ["HedgeStrategy", "DeltaHedge"]
