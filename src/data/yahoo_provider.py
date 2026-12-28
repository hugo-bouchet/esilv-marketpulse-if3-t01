"""Yahoo Finance provider: downloads the prices and turns them into canonical rows.

A canonical row: {"date": "2026-01-05", "ticker": "RNO", "close": 36.08, "adj_close": 33.53}
"""

import math

import yfinance as yf

from data.errors import DataUnavailableError
from data.universe import INTERVAL, LOOKBACK, get_asset


def to_float_or_none(value) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(number) else number


def history_to_rows(history, ticker: str) -> list[dict]:
    rows = []
    for timestamp, record in history.iterrows():
        rows.append(
            {
                "date": timestamp.strftime("%Y-%m-%d"),
                "ticker": ticker,
                "close": to_float_or_none(record.get("Close")),
                "adj_close": to_float_or_none(record.get("Adj Close", record.get("Close"))),
            }
        )
    return rows


def fetch_yahoo_rows(ticker: str, period: str = LOOKBACK, interval: str = INTERVAL) -> list[dict]:
    symbol = get_asset(ticker)["yahoo_symbol"]
    try:
        history = yf.Ticker(symbol).history(period=period, interval=interval, auto_adjust=False)
    except Exception as exc:  # yfinance raises all kinds of errors (network, rate limit...)
        raise DataUnavailableError(f"Yahoo Finance unavailable for {symbol}: {exc}") from exc
    if history is None or history.empty:
        raise DataUnavailableError(f"No Yahoo Finance data for {symbol}")
    return history_to_rows(history, ticker)


def fetch_all_yahoo(tickers, period: str = LOOKBACK, interval: str = INTERVAL) -> dict:
    return {ticker: fetch_yahoo_rows(ticker, period, interval) for ticker in tickers}
