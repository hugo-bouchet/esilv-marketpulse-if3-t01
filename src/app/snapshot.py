"""Builds the snapshot shared by the terminal and the dashboard.

Data is loaded once, cleaned, aligned and computed here, then both front ends only
display it. All the formulas live in analytics/.
"""

from datetime import date, datetime, timedelta

from analytics.alignment import align_series, excluded_dates, extract_values
from analytics.performance import (
    base_100,
    cumulative_returns,
    daily_returns,
    period_return,
    relative_performance,
    relative_series,
)
from data.errors import DataUnavailableError
from data.quality import clean_all
from data.sample_provider import load_metadata, load_sample
from data.universe import (
    ASSETS,
    BENCHMARK_TICKER,
    INSTRUMENT_TICKERS,
    INTERVAL_LABEL,
    all_tickers,
)
from data.yahoo_provider import fetch_all_yahoo

WINDOWS = {"1M": 31, "3M": 92, "6M": 183, "YTD": None, "1Y": None}  # calendar days
WINDOW_LABELS = {
    "1M": "1 month",
    "3M": "3 months",
    "6M": "6 months",
    "YTD": "Year to date",
    "1Y": "1 year",
}
PRICE_FIELDS = {
    "close": "Close: price return, comparable with the CAC 40 price index",
    "adj_close": "Adjusted close (Adj Close): dividends reinvested",
}
MIN_SESSIONS_1Y = 200


def load_market_data(source: str = "yahoo", allow_fallback: bool = True) -> dict:
    if source not in ("yahoo", "sample"):
        raise ValueError(f"Unknown source: {source} (expected: yahoo or sample)")
    warnings = []
    if source == "yahoo":
        try:
            rows_by_ticker = fetch_all_yahoo(all_tickers())
            now = datetime.now().strftime("%Y-%m-%d %H:%M")
            return {
                "rows_by_ticker": rows_by_ticker,
                "source": "yahoo",
                "is_live": True,
                "source_label": f"Yahoo Finance via yfinance - LIVE (retrieved {now})",
                "warnings": warnings,
            }
        except DataUnavailableError as exc:
            if not allow_fallback:
                raise
            warnings.append(f"{exc}. Falling back to the offline sample (NOT LIVE data).")

    extracted_at = load_metadata().get("extracted_at", "unknown date")
    return {
        "rows_by_ticker": load_sample(),
        "source": "sample",
        "is_live": False,
        "source_label": f"Offline sample, Yahoo extraction of {extracted_at} - NOT LIVE",
        "warnings": warnings,
    }


def window_start(last_date: str, window: str) -> str | None:
    if window not in WINDOWS:
        raise ValueError(f"Unknown window: {window}")
    end = date.fromisoformat(last_date)
    if window == "YTD":
        return date(end.year, 1, 1).isoformat()
    if WINDOWS[window] is None:
        return None
    return (end - timedelta(days=WINDOWS[window])).isoformat()


def describe_exclusions(excluded: dict) -> list[str]:
    messages = []
    for ticker, dates in excluded.items():
        if dates:
            shown = ", ".join(dates[:3]) + ("..." if len(dates) > 3 else "")
            messages.append(
                f"{ticker}: {len(dates)} date(s) missing from the other series, excluded ({shown})."
            )
    return messages


def build_snapshot(market_data: dict, window: str = "1Y", field: str = "close") -> dict:
    if field not in PRICE_FIELDS:
        raise ValueError(f"Unknown price field: {field}")
    rows_by_ticker = market_data["rows_by_ticker"]
    warnings = list(market_data.get("warnings", []))

    missing = [ticker for ticker in all_tickers() if not rows_by_ticker.get(ticker)]
    if missing:
        raise DataUnavailableError(f"Missing or empty series: {', '.join(missing)}")

    cleaned, issues = clean_all({ticker: rows_by_ticker[ticker] for ticker in all_tickers()}, field)
    for ticker, ticker_issues in issues.items():
        if ticker_issues:
            warnings.append(f"{ticker}: {len(ticker_issues)} row(s) dropped (quality checks).")

    full = align_series(cleaned)
    all_dates = [row["date"] for row in full[BENCHMARK_TICKER]]
    excluded = excluded_dates(cleaned, all_dates)
    warnings += describe_exclusions(excluded)

    # base 100 restarts on the first session of the selected window
    start = window_start(all_dates[-1], window)
    aligned = {
        ticker: [row for row in rows if start is None or row["date"] >= start]
        for ticker, rows in full.items()
    }
    dates = [row["date"] for row in aligned[BENCHMARK_TICKER]]
    if len(dates) < 2:
        raise ValueError(
            f"Not enough common sessions in the {window} window ({len(dates)}): "
            "at least 2 are required."
        )
    if window == "1Y" and len(dates) < MIN_SESSIONS_1Y:
        warnings.append(f"Incomplete history: {len(dates)} common sessions over 1 year.")

    benchmark_prices = extract_values(aligned[BENCHMARK_TICKER], field)
    benchmark_return = period_return(benchmark_prices)
    series = {}
    for ticker in all_tickers():
        asset = ASSETS[ticker]
        prices = extract_values(aligned[ticker], field)
        total = period_return(prices)
        is_benchmark = ticker == BENCHMARK_TICKER
        series[ticker] = {
            "ticker": ticker,
            "name": asset["name"],
            "role": asset["role"],
            "exchange": asset["exchange"],
            "currency": asset["currency"],
            "unit": asset["unit"],
            "prices": prices,
            "last_price": prices[-1],
            "base_100": base_100(prices),
            "cumulative": cumulative_returns(prices),
            "daily_returns": daily_returns(prices),
            "period_return": total,
            "relative_performance": None
            if is_benchmark
            else relative_performance(total, benchmark_return),
            "relative_series": None if is_benchmark else relative_series(prices, benchmark_prices),
        }

    return {
        "source": market_data["source"],
        "source_label": market_data["source_label"],
        "is_live": market_data["is_live"],
        "window": window,
        "window_label": WINDOW_LABELS[window],
        "field": field,
        "field_label": PRICE_FIELDS[field],
        "frequency": INTERVAL_LABEL,
        "start_date": dates[0],
        "end_date": dates[-1],
        "observations": len(dates),
        "dates": dates,
        "benchmark": BENCHMARK_TICKER,
        "instruments": list(INSTRUMENT_TICKERS),
        "series": series,
        "excluded_dates": excluded,
        "warnings": warnings,
    }


def headline(snapshot: dict) -> str:
    """One sentence that answers the project question with the figures of the snapshot."""
    benchmark = snapshot["series"][snapshot["benchmark"]]["name"]
    ranked = sorted(
        (snapshot["series"][ticker] for ticker in snapshot["instruments"]),
        key=lambda item: item["relative_performance"],
        reverse=True,
    )
    parts = []
    for item in ranked:
        gap = item["relative_performance"]
        target = f"the {benchmark}" if not parts else "it"
        if abs(gap) < 0.05:
            parts.append(f"{item['name']} moved in line with {target}")
        elif gap > 0:
            parts.append(f"{item['name']} beat {target} by {gap:.1f} pts")
        else:
            parts.append(f"{item['name']} lagged {target} by {-gap:.1f} pts")
    signs = {gap > 0 for gap in (item["relative_performance"] for item in ranked)}
    joined = (" while " if len(signs) > 1 else " and ").join(parts)
    return f"From {snapshot['start_date']} to {snapshot['end_date']}, {joined}."
