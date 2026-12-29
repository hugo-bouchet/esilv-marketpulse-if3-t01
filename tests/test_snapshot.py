import pytest

from app import snapshot as snapshot_module
from app.snapshot import build_snapshot, headline, load_market_data, window_start
from data.errors import DataUnavailableError


def test_snapshot_contains_three_series(market_data):
    result = build_snapshot(market_data)
    assert set(result["series"]) == {"RNO", "TTE", "CAC40"}
    assert result["benchmark"] == "CAC40"
    assert result["observations"] == 4


def test_snapshot_period_returns_and_relative_performance(market_data):
    series = build_snapshot(market_data)["series"]
    assert series["RNO"]["period_return"] == pytest.approx(10.0)
    assert series["TTE"]["period_return"] == pytest.approx(5.0)
    assert series["CAC40"]["period_return"] == pytest.approx(2.0)
    assert series["RNO"]["relative_performance"] == pytest.approx(8.0)
    assert series["TTE"]["relative_performance"] == pytest.approx(3.0)
    assert series["CAC40"]["relative_performance"] is None


def test_snapshot_base_100_starts_at_100_for_every_series(market_data):
    series = build_snapshot(market_data)["series"]
    assert all(item["base_100"][0] == 100.0 for item in series.values())


def test_snapshot_adj_close_field(market_data):
    series = build_snapshot(market_data, field="adj_close")["series"]
    assert series["TTE"]["period_return"] == pytest.approx(10.0)


def test_snapshot_misaligned_data_uses_common_dates_and_warns(market_data, misaligned_rows):
    market_data["rows_by_ticker"] = misaligned_rows
    result = build_snapshot(market_data)
    assert result["dates"] == ["2026-01-05", "2026-01-08"]
    assert result["excluded_dates"]["CAC40"] == ["2026-01-06", "2026-01-07", "2026-01-09"]
    assert any("TTE" in warning for warning in result["warnings"])


def test_snapshot_missing_series_raises(market_data):
    del market_data["rows_by_ticker"]["TTE"]
    with pytest.raises(DataUnavailableError, match="TTE"):
        build_snapshot(market_data)


def test_snapshot_window_too_short_raises(market_data):
    for rows in market_data["rows_by_ticker"].values():
        for row in rows:
            row["date"] = row["date"].replace("2026-01-0", "2025-12-2")
    market_data["rows_by_ticker"]["RNO"][-1]["date"] = "2026-01-02"
    market_data["rows_by_ticker"]["TTE"][-1]["date"] = "2026-01-02"
    market_data["rows_by_ticker"]["CAC40"][-1]["date"] = "2026-01-02"
    with pytest.raises(ValueError, match="YTD"):
        build_snapshot(market_data, window="YTD")


@pytest.mark.parametrize(
    ("window", "expected"),
    [("1M", "2026-11-18"), ("YTD", "2026-01-01"), ("1Y", None)],
)
def test_window_start(window, expected):
    assert window_start("2026-12-19", window) == expected


def test_unknown_field_raises(market_data):
    with pytest.raises(ValueError):
        build_snapshot(market_data, field="open")


def test_load_market_data_falls_back_to_sample(monkeypatch, aligned_rows):
    def offline(tickers):
        raise DataUnavailableError("Yahoo offline")

    monkeypatch.setattr(snapshot_module, "fetch_all_yahoo", offline)
    monkeypatch.setattr(snapshot_module, "load_sample", lambda: aligned_rows)
    monkeypatch.setattr(snapshot_module, "load_metadata", lambda: {"extracted_at": "2026-12-20"})
    data = load_market_data("yahoo")
    assert data["is_live"] is False
    assert "NOT LIVE" in data["source_label"]
    assert "Yahoo offline" in data["warnings"][0]


def test_load_market_data_without_fallback_raises(monkeypatch):
    def offline(tickers):
        raise DataUnavailableError("Yahoo offline")

    monkeypatch.setattr(snapshot_module, "fetch_all_yahoo", offline)
    with pytest.raises(DataUnavailableError):
        load_market_data("yahoo", allow_fallback=False)


def test_load_market_data_live_is_labelled_live(monkeypatch, aligned_rows):
    monkeypatch.setattr(snapshot_module, "fetch_all_yahoo", lambda tickers: aligned_rows)
    data = load_market_data("yahoo")
    assert data["is_live"] is True
    assert "LIVE" in data["source_label"]


def test_headline_ranks_instruments_by_gap(market_data):
    text = headline(build_snapshot(market_data))
    assert text.startswith("From 2026-01-05 to 2026-01-08, Renault beat the CAC 40 by 8.0 pts")
    assert text.endswith(" and TotalEnergies beat it by 3.0 pts.")


def test_headline_with_opposite_results(market_data):
    for row in market_data["rows_by_ticker"]["TTE"]:
        row["close"] = 100 - (row["close"] - 100)
    assert " while TotalEnergies lagged it by" in headline(build_snapshot(market_data))
