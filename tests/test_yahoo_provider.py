"""Yahoo provider tests WITHOUT network: yfinance is replaced by a fake object."""

import pandas as pd
import pytest

from data import yahoo_provider
from data.errors import DataUnavailableError


def fake_history():
    index = pd.DatetimeIndex(["2026-01-05", "2026-01-06"]).tz_localize("Europe/Paris")
    return pd.DataFrame(
        {"Close": [36.08, float("nan")], "Adj Close": [33.53, 33.03], "Volume": [1, 2]},
        index=index,
    )


class FakeTicker:
    requested = []

    def __init__(self, symbol, history=None, error=None):
        FakeTicker.requested.append(symbol)
        self._history = fake_history() if history is None else history
        self._error = error

    def history(self, **kwargs):
        if self._error:
            raise self._error
        return self._history


def test_history_to_rows_produces_canonical_rows():
    rows = yahoo_provider.history_to_rows(fake_history(), "RNO")
    assert rows[0] == {"date": "2026-01-05", "ticker": "RNO", "close": 36.08, "adj_close": 33.53}


def test_history_to_rows_turns_nan_into_none():
    rows = yahoo_provider.history_to_rows(fake_history(), "RNO")
    assert rows[1]["close"] is None


def test_fetch_uses_yahoo_symbol_but_returns_canonical_ticker(monkeypatch):
    FakeTicker.requested = []
    monkeypatch.setattr(yahoo_provider.yf, "Ticker", FakeTicker)
    rows = yahoo_provider.fetch_yahoo_rows("CAC40")
    assert FakeTicker.requested == ["^FCHI"]
    assert {row["ticker"] for row in rows} == {"CAC40"}


def test_fetch_empty_history_raises(monkeypatch):
    monkeypatch.setattr(
        yahoo_provider.yf, "Ticker", lambda symbol: FakeTicker(symbol, history=pd.DataFrame())
    )
    with pytest.raises(DataUnavailableError):
        yahoo_provider.fetch_yahoo_rows("RNO")


def test_fetch_network_error_raises_data_unavailable(monkeypatch):
    monkeypatch.setattr(
        yahoo_provider.yf,
        "Ticker",
        lambda symbol: FakeTicker(symbol, error=ConnectionError("offline")),
    )
    with pytest.raises(DataUnavailableError, match="offline"):
        yahoo_provider.fetch_yahoo_rows("TTE")


def test_unknown_ticker_raises():
    with pytest.raises(ValueError):
        yahoo_provider.fetch_yahoo_rows("AAPL")
