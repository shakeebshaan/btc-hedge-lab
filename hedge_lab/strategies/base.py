"""Base class every hedging strategy inherits from."""
from abc import ABC, abstractmethod

import pandas as pd

from hedge_lab.costs import RealisticCosts
from hedge_lab.metrics import Result


class HedgeStrategy(ABC):
    """A hedging strategy operates on BTC price history and produces a Result."""

    @abstractmethod
    def run(self, btc: pd.DataFrame, costs: RealisticCosts | None = None) -> Result:
        ...
