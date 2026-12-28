"""Small hand-written series used by every test (no network)."""

import pytest

DATES = ["2026-01-05", "2026-01-06", "2026-01-07", "2026-01-08"]


def make_rows(ticker, dates, closes, adj_closes=None):
    adj_closes = adj_closes or closes
    return [
        {"date": date, "ticker": ticker, "close": close, "adj_close": adj}
        for date, close, adj in zip(dates, closes, adj_closes, strict=True)
    ]


@pytest.fixture
def aligned_rows():
    """RNO +10%, TTE +5%, CAC40 +2% over 4 common sessions."""
    return {
        "RNO": make_rows("RNO", DATES, [40.0, 42.0, 41.0, 44.0]),
        "TTE": make_rows("TTE", DATES, [60.0, 59.0, 61.0, 63.0], [57.0, 56.0, 58.0, 62.7]),
        "CAC40": make_rows("CAC40", DATES, [8000.0, 8080.0, 8040.0, 8160.0]),
    }


@pytest.fixture
def misaligned_rows():
    """RNO misses 01-07, the CAC 40 has an extra session (01-09), TTE has a missing price."""
    return {
        "RNO": make_rows("RNO", ["2026-01-05", "2026-01-06", "2026-01-08"], [40.0, 42.0, 44.0]),
        "TTE": make_rows("TTE", DATES, [60.0, None, 61.0, 63.0]),
        "CAC40": make_rows(
            "CAC40", [*DATES, "2026-01-09"], [8000.0, 8080.0, 8040.0, 8160.0, 8200.0]
        ),
    }


@pytest.fixture
def market_data(aligned_rows):
    return {
        "rows_by_ticker": aligned_rows,
        "source": "sample",
        "is_live": False,
        "source_label": "Test data - NOT LIVE",
        "warnings": [],
    }
