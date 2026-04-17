"""Load BTC OHLCV + funding-rate data from CSV."""
from pathlib import Path

import pandas as pd


def load_btc(path: str | Path) -> pd.DataFrame:
    """Load BTC OHLCV data.

    Expected columns: timestamp, open, high, low, close, volume
    Timestamp must be ISO 8601 UTC.
    """
    df = pd.read_csv(path, parse_dates=["timestamp"])
    df = df.set_index("timestamp").sort_index()
    if df.index.tz is None:
        df.index = df.index.tz_localize("UTC")
    _validate(df)
    return df


def load_funding(path: str | Path) -> pd.Series:
    """Load perp funding rates. Expected: timestamp, rate (as decimal, e.g. 0.0001 = 1 bp)."""
    df = pd.read_csv(path, parse_dates=["timestamp"])
    return df.set_index("timestamp")["rate"].sort_index()


def _validate(df: pd.DataFrame) -> None:
    required = {"open", "high", "low", "close", "volume"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"missing columns: {missing}")
    if df.index.duplicated().any():
        raise ValueError("duplicate timestamps")
    if not df.index.is_monotonic_increasing:
        raise ValueError("timestamps not monotonic")
    if (df[["open", "high", "low", "close"]] < 0).any().any():
        raise ValueError("negative prices")
