def index_by_date(rows: list[dict]) -> dict:
    return {row["date"]: row for row in rows}


def common_dates(rows_by_ticker: dict) -> list[str]:
    """Dates present in every series, sorted."""
    if not rows_by_ticker:
        raise ValueError("No series to align.")
    date_sets = []
    for ticker, rows in rows_by_ticker.items():
        if not rows:
            raise ValueError(f"Series {ticker} is empty.")
        date_sets.append({row["date"] for row in rows})
    return sorted(set.intersection(*date_sets))


def align_series(rows_by_ticker: dict) -> dict:
    dates = common_dates(rows_by_ticker)
    if not dates:
        raise ValueError("No common date between the series.")
    aligned = {}
    for ticker, rows in rows_by_ticker.items():
        by_date = index_by_date(rows)
        aligned[ticker] = [by_date[date] for date in dates]
    return aligned


def excluded_dates(rows_by_ticker: dict, kept_dates: list[str]) -> dict:
    kept = set(kept_dates)
    return {
        ticker: sorted({row["date"] for row in rows} - kept)
        for ticker, rows in rows_by_ticker.items()
    }


def extract_values(rows: list[dict], field: str = "close") -> list[float]:
    return [float(row[field]) for row in rows]
