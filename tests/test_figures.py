import pytest

from app.figures import comparison_figure, kpi_rows
from app.snapshot import build_snapshot


@pytest.fixture
def snapshot(market_data):
    return build_snapshot(market_data)


def test_base_100_figure_has_three_curves(snapshot):
    figure = comparison_figure(snapshot, "base_100")
    assert len(figure.data) == 3
    assert all(trace.y[0] == 100.0 for trace in figure.data)


def test_relative_view_excludes_benchmark(snapshot):
    names = [trace.name for trace in comparison_figure(snapshot, "relative").data]
    assert names == ["Renault (RNO)", "TotalEnergies (TTE)"]


def test_daily_returns_view_starts_on_second_date(snapshot):
    trace = comparison_figure(snapshot, "daily_returns").data[0]
    assert list(trace.x) == snapshot["dates"][1:]


def test_unknown_view_raises(snapshot):
    with pytest.raises(ValueError):
        comparison_figure(snapshot, "volatility")


def test_kpi_rows_verdicts(snapshot):
    rows = {row["asset"]: row for row in kpi_rows(snapshot)}
    assert rows["Renault (RNO)"]["verdict"] == "Outperforms"
    assert rows["Renault (RNO)"]["gap"] == "+8.00 pts"
    assert rows["CAC 40 (CAC40)"]["gap"] == "benchmark"


def test_curves_end_with_their_last_value(snapshot):
    labels = [note.text for note in comparison_figure(snapshot, "cumulative").layout.annotations]
    assert "<b>RNO +10.0%</b>" in labels


def test_daily_returns_view_has_no_end_labels(snapshot):
    assert len(comparison_figure(snapshot, "daily_returns").layout.annotations) == 0
