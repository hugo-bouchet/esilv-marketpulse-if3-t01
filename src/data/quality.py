import math


def is_valid_price(value) -> bool:
    if isinstance(value, bool) or not isinstance(value, int | float):
        return False
    return not math.isnan(value) and value > 0


def clean_rows(rows: list[dict], field: str = "close") -> tuple[list[dict], list[str]]:
    """Drop unusable rows and return (rows sorted by date, list of issues).

    Nothing is filled in: a missing price just removes the row. For a duplicated date
    the last row wins.
    """
    issues = []
    by_date = {}
    for row in rows:
        date = row.get("date")
        if not date:
            issues.append("row without a date dropped")
            continue
        if not is_valid_price(row.get(field)):
            issues.append(f"{date}: missing or invalid '{field}' price, row dropped")
            continue
        if date in by_date:
            issues.append(f"{date}: duplicated date, last value kept")
        by_date[date] = row
    return [by_date[date] for date in sorted(by_date)], issues


def clean_all(rows_by_ticker: dict, field: str = "close") -> tuple[dict, dict]:
    cleaned, issues = {}, {}
    for ticker, rows in rows_by_ticker.items():
        cleaned[ticker], issues[ticker] = clean_rows(rows, field)
    return cleaned, issues
