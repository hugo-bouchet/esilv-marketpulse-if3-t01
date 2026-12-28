"""Offline sample (data/sample/): a frozen Yahoo extraction, used when Yahoo is down.

Regenerate it from the repository root with: PYTHONPATH=src python -m data.sample_provider
"""

import csv
import json
from datetime import datetime
from pathlib import Path

from data.errors import DataUnavailableError
from data.universe import all_tickers
from data.yahoo_provider import fetch_all_yahoo

SAMPLE_DIR = Path(__file__).resolve().parents[2] / "data" / "sample"
SAMPLE_PRICES = SAMPLE_DIR / "prices_sample.csv"
SAMPLE_METADATA = SAMPLE_DIR / "metadata.json"
FIELDS = ["date", "ticker", "close", "adj_close"]


def parse_price(text: str) -> float | None:
    if text is None or text.strip() in ("", "None"):
        return None
    return float(text)


def save_sample(
    rows_by_ticker: dict,
    prices_path: Path = SAMPLE_PRICES,
    metadata_path: Path = SAMPLE_METADATA,
    source: str = "Yahoo Finance via yfinance",
) -> None:
    prices_path.parent.mkdir(parents=True, exist_ok=True)
    with open(prices_path, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        for ticker in sorted(rows_by_ticker):
            for row in rows_by_ticker[ticker]:
                writer.writerow({field: row[field] for field in FIELDS})

    metadata = {
        "source": source,
        "extracted_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "tickers": sorted(rows_by_ticker),
        "rows": sum(len(rows) for rows in rows_by_ticker.values()),
        "warning": "Frozen offline sample: NOT LIVE data.",
    }
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")


def load_sample(prices_path: Path = SAMPLE_PRICES) -> dict:
    if not prices_path.exists():
        raise DataUnavailableError(f"Offline sample not found: {prices_path}")
    rows_by_ticker: dict = {}
    with open(prices_path, encoding="utf-8", newline="") as file:
        for raw in csv.DictReader(file):
            row = {
                "date": raw["date"],
                "ticker": raw["ticker"],
                "close": parse_price(raw["close"]),
                "adj_close": parse_price(raw["adj_close"]),
            }
            rows_by_ticker.setdefault(row["ticker"], []).append(row)
    return rows_by_ticker


def load_metadata(metadata_path: Path = SAMPLE_METADATA) -> dict:
    if not metadata_path.exists():
        return {}
    return json.loads(metadata_path.read_text(encoding="utf-8"))


def main() -> None:
    rows_by_ticker = fetch_all_yahoo(all_tickers())
    save_sample(rows_by_ticker)
    total = sum(len(rows) for rows in rows_by_ticker.values())
    print(f"Sample written: {SAMPLE_PRICES} ({total} rows)")


if __name__ == "__main__":
    main()
