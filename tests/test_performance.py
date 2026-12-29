import pytest

from analytics.performance import (
    base_100,
    cumulative_returns,
    daily_returns,
    period_return,
    relative_performance,
    relative_series,
)


def test_base_100_starts_at_100():
    assert base_100([40.0, 42.0, 44.0])[0] == 100.0


def test_base_100_known_values():
    assert base_100([40.0, 42.0, 44.0]) == pytest.approx([100.0, 105.0, 110.0])


@pytest.mark.parametrize(
    ("prices", "expected"),
    [
        ([100.0, 110.0], 10.0),
        ([100.0, 90.0], -10.0),
        ([50.0, 70.0, 50.0], 0.0),
        ([8000.0, 8160.0], 2.0),
    ],
)
def test_period_return_known_values(prices, expected):
    assert period_return(prices) == pytest.approx(expected)


def test_cumulative_returns_start_at_zero():
    assert cumulative_returns([40.0, 42.0, 44.0]) == pytest.approx([0.0, 5.0, 10.0])


def test_daily_returns_known_values():
    assert daily_returns([100.0, 110.0, 99.0]) == pytest.approx([10.0, -10.0])


def test_daily_returns_single_price_gives_no_return():
    assert daily_returns([100.0]) == []


def test_relative_performance_is_difference_in_points():
    assert relative_performance(10.0, 2.0) == pytest.approx(8.0)
    assert relative_performance(-3.0, 2.0) == pytest.approx(-5.0)


def test_relative_series_known_values():
    assert relative_series([40.0, 44.0], [8000.0, 8160.0]) == pytest.approx([0.0, 8.0])


@pytest.mark.parametrize("function", [period_return, base_100, daily_returns, cumulative_returns])
def test_empty_series_raises(function):
    with pytest.raises(ValueError):
        function([])


def test_non_positive_first_price_raises():
    with pytest.raises(ValueError):
        period_return([0.0, 10.0])


def test_relative_series_requires_same_length():
    with pytest.raises(ValueError):
        relative_series([1.0, 2.0], [1.0])
