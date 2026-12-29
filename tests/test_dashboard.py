import main as entrypoint
from app.dashboard import create_app, update_dashboard


def collect_ids(component, found=None):
    found = set() if found is None else found
    if getattr(component, "id", None):
        found.add(component.id)
    children = getattr(component, "children", None)
    if isinstance(children, list):
        for child in children:
            collect_ids(child, found)
    elif children is not None and not isinstance(children, str):
        collect_ids(children, found)
    return found


def test_layout_has_graph_kpis_and_controls(market_data):
    ids = collect_ids(create_app(market_data).layout)
    assert {"comparison-graph", "kpi-table", "tiles", "headline", "window", "view", "field"} <= ids


def test_update_dashboard_fills_every_output(market_data):
    figure, tiles, answer, table, period, alerts = update_dashboard(
        market_data, "1M", "base_100", "close"
    )
    _, body = table.children
    assert len(figure.data) == 3
    assert len(tiles) == 3
    assert len(body.children) == 3
    assert answer.startswith("From 2026-01-05")
    assert "2026-01-05" in period
    assert alerts == []


def test_tiles_show_returns_and_gaps(market_data):
    _, tiles, *_ = update_dashboard(market_data, "1M", "base_100", "close")
    rno_tile = str(tiles[0])
    assert "+10.00%" in rno_tile
    assert "+8.00 pts vs CAC 40" in rno_tile


def test_update_dashboard_warns_when_history_is_incomplete(market_data):
    *_, alerts = update_dashboard(market_data, "1Y", "base_100", "close")
    assert "Incomplete history" in alerts[0].children


def test_update_dashboard_shows_explicit_error(market_data):
    market_data["rows_by_ticker"]["RNO"] = []
    figure, tiles, answer, table, period, alerts = update_dashboard(
        market_data, "1Y", "base_100", "close"
    )
    assert table == []
    assert "n/a" in str(tiles[0])
    assert "unavailable" in period
    assert "RNO" in alerts[0].children


def test_create_app_without_data_shows_error_message():
    app = create_app(None, "Yahoo offline")
    assert "Yahoo offline" in str(app.layout)


def test_main_accepts_dashboard_options():
    args = entrypoint.parse_args(["--dashboard", "--port", "8051"])
    assert args.dashboard is True
    assert args.port == 8051
