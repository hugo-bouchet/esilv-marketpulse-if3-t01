"""Return calculations, all in %. Gaps against the index are in percentage points."""

from itertools import pairwise


def check_prices(prices: list[float]) -> None:
    if not prices:
        raise ValueError("The price series is empty.")
    if prices[0] <= 0:
        raise ValueError("The first price must be strictly positive.")


def period_return(prices: list[float]) -> float:
    check_prices(prices)
    return (prices[-1] / prices[0] - 1) * 100


def base_100(prices: list[float]) -> list[float]:
    check_prices(prices)
    return [price / prices[0] * 100 for price in prices]


def cumulative_returns(prices: list[float]) -> list[float]:
    return [value - 100 for value in base_100(prices)]


def daily_returns(prices: list[float]) -> list[float]:
    check_prices(prices)
    returns = []
    for previous, current in pairwise(prices):
        if previous <= 0:
            raise ValueError("A zero or negative price prevents the return calculation.")
        returns.append((current / previous - 1) * 100)
    return returns


def relative_performance(instrument_return: float, benchmark_return: float) -> float:
    # > 0 means the instrument beat the index
    return instrument_return - benchmark_return


def relative_series(instrument_prices: list[float], benchmark_prices: list[float]) -> list[float]:
    if len(instrument_prices) != len(benchmark_prices):
        raise ValueError("Both series must be aligned (same length).")
    instrument = cumulative_returns(instrument_prices)
    benchmark = cumulative_returns(benchmark_prices)
    return [a - b for a, b in zip(instrument, benchmark, strict=True)]
