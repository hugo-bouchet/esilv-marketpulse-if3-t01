"""MarketPulse entry point, to run from the repository root.

python src/main.py                     terminal summary (Yahoo, sample if Yahoo fails)
python src/main.py --source sample     offline sample, no network needed
python src/main.py --window 6M         1M, 3M, 6M, YTD or 1Y
python src/main.py --field adj_close   prices adjusted for dividends
"""

import argparse
import sys

from app.snapshot import PRICE_FIELDS, WINDOWS, build_snapshot, load_market_data
from app.terminal import render_snapshot
from data.errors import DataUnavailableError


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="MarketPulse: Renault and TotalEnergies compared with the CAC 40."
    )
    parser.add_argument("--source", choices=["yahoo", "sample"], default="yahoo")
    parser.add_argument(
        "--no-fallback",
        action="store_true",
        help="fail instead of using the offline sample when Yahoo is unavailable",
    )
    parser.add_argument("--window", choices=list(WINDOWS), default="1Y")
    parser.add_argument("--field", choices=list(PRICE_FIELDS), default="close")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        market_data = load_market_data(args.source, allow_fallback=not args.no_fallback)
    except DataUnavailableError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        print("Try: python src/main.py --source sample", file=sys.stderr)
        return 1
    try:
        snapshot = build_snapshot(market_data, window=args.window, field=args.field)
    except (ValueError, DataUnavailableError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(render_snapshot(snapshot, color=sys.stdout.isatty()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
