"""CLI entry point."""
import argparse
import sys
from pathlib import Path

from hedge_lab.data import load_btc
from hedge_lab.strategies import DeltaHedge


def main() -> int:
    p = argparse.ArgumentParser(description="btc-hedge-lab — simulate hedging strategies")
    p.add_argument("--strategy", default="delta_hedge", choices=["delta_hedge"])
    p.add_argument("--data", default="data/btc_1h.csv", help="path to OHLCV csv")
    p.add_argument("--start", default=None, help="YYYY-MM-DD")
    p.add_argument("--end", default=None, help="YYYY-MM-DD")
    p.add_argument("--hedge-ratio", type=float, default=1.0)
    p.add_argument("--rebalance", default="daily", choices=["hourly", "daily", "weekly"])
    args = p.parse_args()

    if not Path(args.data).exists():
        print(f"data file not found: {args.data}", file=sys.stderr)
        return 1

    btc = load_btc(args.data)
    if args.start:
        btc = btc.loc[args.start:]
    if args.end:
        btc = btc.loc[:args.end]

    strategy = DeltaHedge(hedge_ratio=args.hedge_ratio, rebalance=args.rebalance)
    result = strategy.run(btc)

    for k, v in result.summary().items():
        print(f"{k:20s} {v:>12.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
