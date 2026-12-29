import math

from data.quality import clean_all, clean_rows, is_valid_price


def test_is_valid_price():
    assert is_valid_price(10.5)
    assert not is_valid_price(None)
    assert not is_valid_price(math.nan)
    assert not is_valid_price(0.0)
    assert not is_valid_price(-1.0)


def test_clean_rows_drops_missing_and_nan_prices():
    rows = [
        {"date": "2026-01-05", "close": 10.0},
        {"date": "2026-01-06", "close": None},
        {"date": "2026-01-07", "close": math.nan},
    ]
    cleaned, issues = clean_rows(rows)
    assert [row["date"] for row in cleaned] == ["2026-01-05"]
    assert len(issues) == 2


def test_clean_rows_sorts_and_keeps_last_duplicate():
    rows = [
        {"date": "2026-01-07", "close": 12.0},
        {"date": "2026-01-05", "close": 10.0},
        {"date": "2026-01-07", "close": 13.0},
    ]
    cleaned, issues = clean_rows(rows)
    assert [(row["date"], row["close"]) for row in cleaned] == [
        ("2026-01-05", 10.0),
        ("2026-01-07", 13.0),
    ]
    assert "duplicated" in issues[0]


def test_clean_all_reports_issues_per_ticker(misaligned_rows):
    cleaned, issues = clean_all(misaligned_rows)
    assert len(cleaned["TTE"]) == 3
    assert len(issues["TTE"]) == 1
    assert issues["RNO"] == []
