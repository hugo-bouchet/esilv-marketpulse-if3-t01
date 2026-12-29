import pytest

from analytics.alignment import align_series, common_dates, excluded_dates, extract_values


def test_common_dates_of_three_aligned_series(aligned_rows):
    assert common_dates(aligned_rows) == ["2026-01-05", "2026-01-06", "2026-01-07", "2026-01-08"]


def test_align_series_gives_same_dates_for_all_series(misaligned_rows):
    aligned = align_series(misaligned_rows)
    dates = {ticker: [row["date"] for row in rows] for ticker, rows in aligned.items()}
    assert dates["RNO"] == dates["TTE"] == dates["CAC40"]


def test_align_series_drops_dates_missing_in_one_series(misaligned_rows):
    aligned = align_series(misaligned_rows)
    assert [row["date"] for row in aligned["CAC40"]] == ["2026-01-05", "2026-01-06", "2026-01-08"]


def test_excluded_dates_lists_dropped_sessions(misaligned_rows):
    kept = ["2026-01-05", "2026-01-06", "2026-01-08"]
    excluded = excluded_dates(misaligned_rows, kept)
    assert excluded["RNO"] == []
    assert excluded["CAC40"] == ["2026-01-07", "2026-01-09"]


def test_align_series_sorts_unordered_input(aligned_rows):
    aligned_rows["RNO"] = list(reversed(aligned_rows["RNO"]))
    aligned = align_series(aligned_rows)
    assert [row["close"] for row in aligned["RNO"]] == [40.0, 42.0, 41.0, 44.0]


def test_align_series_empty_series_raises(aligned_rows):
    aligned_rows["TTE"] = []
    with pytest.raises(ValueError, match="TTE"):
        align_series(aligned_rows)


def test_align_series_without_common_date_raises():
    rows = {
        "A": [{"date": "2026-01-05", "close": 1.0}],
        "B": [{"date": "2026-01-06", "close": 1.0}],
    }
    with pytest.raises(ValueError, match="common"):
        align_series(rows)


def test_extract_values_reads_requested_field(aligned_rows):
    assert extract_values(aligned_rows["TTE"], "adj_close") == [57.0, 56.0, 58.0, 62.7]
