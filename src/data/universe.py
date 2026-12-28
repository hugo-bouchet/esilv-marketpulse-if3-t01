"""Investment universe: the CAC 40 as benchmark, Renault and TotalEnergies as instruments.

Only the data layer knows the Yahoo symbols, the rest of the app uses the canonical tickers.
"""

import os

LOOKBACK = "1y"
INTERVAL = "1d"
LOOKBACK_LABEL = "1 year"
INTERVAL_LABEL = "Daily (Euronext Paris trading sessions)"

BENCHMARK_TICKER = "CAC40"
INSTRUMENT_TICKERS = ("RNO", "TTE")

ASSETS = {
    "CAC40": {
        "ticker": "CAC40",
        "name": "CAC 40",
        "role": "benchmark",
        "yahoo_symbol": "^FCHI",
        "exchange": "Euronext Paris",
        "currency": "EUR",
        "unit": "points",
        "description": "Price index of the 40 largest companies listed in Paris.",
    },
    "RNO": {
        "ticker": "RNO",
        "name": "Renault",
        "role": "instrument",
        "yahoo_symbol": "RNO.PA",
        "exchange": "Euronext Paris",
        "currency": "EUR",
        "unit": "EUR",
        "description": "Car maker, a cyclical stock and a member of the CAC 40.",
    },
    "TTE": {
        "ticker": "TTE",
        "name": "TotalEnergies",
        "role": "instrument",
        "yahoo_symbol": "TTE.PA",
        "exchange": "Euronext Paris",
        "currency": "EUR",
        "unit": "EUR",
        "description": "Energy major, one of the heaviest weights in the CAC 40.",
    },
}


def all_tickers() -> list[str]:
    return [*INSTRUMENT_TICKERS, BENCHMARK_TICKER]


def get_asset(ticker: str) -> dict:
    if ticker not in ASSETS:
        raise ValueError(f"Unknown ticker: {ticker}")
    return ASSETS[ticker]
