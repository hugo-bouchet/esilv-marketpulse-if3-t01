from app.snapshot import build_snapshot
from app.terminal import render_snapshot


def test_render_snapshot_shows_three_assets_and_relative_performance(market_data):
    text = render_snapshot(build_snapshot(market_data))
    assert "Renault (RNO)" in text
    assert "TotalEnergies (TTE)" in text
    assert "CAC 40 (CAC40)" in text
    assert "+10.00%" in text
    assert "+8.00 pts" in text
    assert "NOT LIVE" in text


def test_render_snapshot_ends_with_the_answer(market_data):
    text = render_snapshot(build_snapshot(market_data))
    assert "Verdict    : From 2026-01-05 to 2026-01-08, Renault beat the CAC 40 by 8.0" in text
    assert "\033[" not in text


def test_colors_are_only_added_on_request(market_data):
    text = render_snapshot(build_snapshot(market_data), color=True)
    assert "\033[32m" in text
