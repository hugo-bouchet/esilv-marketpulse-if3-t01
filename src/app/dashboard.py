"""Dash dashboard. It never downloads or computes anything itself: every change of a
control rebuilds the snapshot and redraws it with app.figures."""

from dash import Dash, Input, Output, dcc, html

from app.figures import (
    COLORS,
    FONT,
    KPI_COLUMNS,
    VIEWS,
    comparison_figure,
    empty_figure,
    kpi_rows,
)
from app.snapshot import WINDOW_LABELS, build_snapshot, headline
from data.errors import DataUnavailableError
from data.universe import ASSETS, all_tickers

QUESTION = (
    "Over the same period, did Renault (a cyclical stock) and TotalEnergies (an energy stock) "
    "do better or worse than their benchmark index, the CAC 40?"
)
NAVY, GREEN, RED, GREY = "#1F3B73", "#1b7f3b", "#b3261e", "#5f6b7a"
PAGE = {"fontFamily": FONT, "background": "#f4f6fa", "minHeight": "100vh", "paddingBottom": "30px"}
BODY = {"maxWidth": "1150px", "margin": "0 auto", "padding": "0 16px"}
PANEL = {
    "background": "white",
    "borderRadius": "10px",
    "boxShadow": "0 1px 4px rgba(0, 0, 0, 0.08)",
    "padding": "14px 18px",
    "marginTop": "14px",
}
CELL = {"padding": "7px 10px", "borderBottom": "1px solid #e3e6eb", "textAlign": "center"}
ALERT_COLORS = {
    "info": ("#e8f4fd", "#0b4f79"),
    "warning": ("#fff4e5", "#8a5300"),
    "error": ("#fdecea", "#8b1a1a"),
}


def alert(message: str, level: str = "warning") -> html.Div:
    background, color = ALERT_COLORS[level]
    return html.Div(
        message,
        style={
            "background": background,
            "color": color,
            "padding": "8px 12px",
            "borderRadius": "6px",
            "marginTop": "8px",
        },
    )


def tone(value: float | None) -> str:
    if value is None or value == 0:
        return NAVY
    return GREEN if value > 0 else RED


def header(source_label: str | None = None, is_live: bool = False) -> html.Div:
    badge = []
    if source_label:
        badge = [
            html.Span(
                "LIVE" if is_live else "NOT LIVE",
                style={
                    "background": "#2e9e5b" if is_live else "#e8890c",
                    "borderRadius": "12px",
                    "padding": "3px 10px",
                    "fontWeight": "bold",
                    "fontSize": "12px",
                    "marginRight": "8px",
                },
            ),
            html.Span(source_label, style={"fontSize": "13px", "opacity": 0.85}),
        ]
    return html.Div(
        html.Div(
            [
                html.H1("MarketPulse", style={"margin": "0", "letterSpacing": "1px"}),
                html.P(QUESTION, style={"fontSize": "16px", "margin": "6px 0 10px"}),
                html.Div(badge),
            ],
            style=BODY,
        ),
        style={"background": NAVY, "color": "white", "padding": "22px 0"},
    )


def asset_tile(ticker: str, item: dict | None = None) -> html.Div:
    """Identification of one asset, with its figures when the snapshot is available."""
    asset = ASSETS[ticker]
    role = "Benchmark index" if asset["role"] == "benchmark" else "Instrument"
    lines = [
        html.Div(
            f"{asset['name']} ({ticker})",
            style={"fontWeight": "bold", "fontSize": "17px", "color": COLORS[ticker]},
        ),
        html.Div(
            f"{role} - {asset['exchange']} - {asset['currency']} - Yahoo: {asset['yahoo_symbol']}",
            style={"fontSize": "12px", "color": GREY},
        ),
    ]
    if item is None:
        lines.append(html.Div("n/a", style={"fontSize": "30px", "color": GREY}))
    else:
        gap = item["relative_performance"]
        lines += [
            html.Div(
                f"{item['period_return']:+.2f}%",
                style={"fontSize": "32px", "fontWeight": "bold", "color": tone(gap)},
            ),
            html.Div(
                "benchmark" if gap is None else f"{gap:+.2f} pts vs CAC 40",
                style={"fontWeight": "bold", "color": tone(gap)},
            ),
            html.Div(
                f"Last price: {item['last_price']:.2f} {item['unit']}",
                style={"fontSize": "13px", "color": GREY},
            ),
        ]
    lines.append(html.P(asset["description"], style={"fontSize": "12px", "color": GREY}))
    return html.Div(
        lines,
        style={
            **PANEL,
            "flex": "1",
            "minWidth": "250px",
            "borderTop": f"4px solid {COLORS[ticker]}",
        },
    )


def asset_tiles(snapshot: dict | None = None) -> list:
    return [
        asset_tile(ticker, None if snapshot is None else snapshot["series"][ticker])
        for ticker in all_tickers()
    ]


def kpi_table(rows: list[dict]) -> html.Table:
    verdict_colors = {"Outperforms": GREEN, "Underperforms": RED}
    head = html.Thead(html.Tr([html.Th(column["name"], style=CELL) for column in KPI_COLUMNS]))
    body = html.Tbody(
        [
            html.Tr(
                [
                    html.Td(
                        row[column["id"]],
                        style={**CELL, "color": verdict_colors.get(row[column["id"]])},
                    )
                    for column in KPI_COLUMNS
                ]
            )
            for row in rows
        ]
    )
    return html.Table([head, body], style={"width": "100%", "borderCollapse": "collapse"})


def controls() -> html.Div:
    radio = {"inline": True, "inputStyle": {"marginRight": "4px", "marginLeft": "10px"}}
    return html.Div(
        [
            html.Div(
                [
                    html.Label("Period", style={"fontWeight": "bold"}),
                    dcc.RadioItems(
                        id="window",
                        options=[
                            {"label": text, "value": key} for key, text in WINDOW_LABELS.items()
                        ],
                        value="1Y",
                        **radio,
                    ),
                ]
            ),
            html.Div(
                [
                    html.Label("Chart view", style={"fontWeight": "bold"}),
                    dcc.Dropdown(
                        id="view",
                        options=[{"label": v["label"], "value": k} for k, v in VIEWS.items()],
                        value="base_100",
                        clearable=False,
                    ),
                ],
                style={"minWidth": "300px"},
            ),
            html.Div(
                [
                    html.Label("Price field", style={"fontWeight": "bold"}),
                    dcc.RadioItems(
                        id="field",
                        options=[
                            {"label": "Close (price return)", "value": "close"},
                            {"label": "Adj Close (dividends)", "value": "adj_close"},
                        ],
                        value="close",
                        **radio,
                    ),
                ]
            ),
        ],
        style={**PANEL, "display": "flex", "gap": "24px", "flexWrap": "wrap"},
    )


def methodology() -> html.Details:
    return html.Details(
        [
            html.Summary("Methodology and assumptions", style={"fontWeight": "bold"}),
            html.Ul(
                [
                    html.Li("Daily Yahoo Finance series over 1 year, same dates for all three."),
                    html.Li("Only the sessions common to the three series are kept."),
                    html.Li("No value is invented: missing days are never filled in."),
                    html.Li("Base 100 and returns restart on the first day of the period."),
                    html.Li("Close: price return, consistent with the CAC 40 (a price index)."),
                    html.Li("Adj Close: includes dividends, to be interpreted with care."),
                    html.Li("Gap vs CAC 40 = instrument return - index return (% points)."),
                ]
            ),
        ],
        style=PANEL,
    )


def update_dashboard(market_data: dict, window: str, view: str, field: str) -> tuple:
    """Callback body: (figure, tiles, headline, KPI table, period, alerts)."""
    try:
        snapshot = build_snapshot(market_data, window=window, field=field)
    except (ValueError, DataUnavailableError) as exc:
        message = f"Insufficient or unavailable data: {exc}"
        return (
            empty_figure(message),
            asset_tiles(),
            "No answer for this period.",
            [],
            "Period: unavailable",
            [alert(message, "error")],
        )

    period = (
        f"Period: from {snapshot['start_date']} to {snapshot['end_date']} "
        f"({snapshot['observations']} common sessions) - {snapshot['frequency']} - "
        f"{snapshot['field_label']}. Prices in EUR, index in points, gaps in percentage points."
    )
    return (
        comparison_figure(snapshot, view),
        asset_tiles(snapshot),
        headline(snapshot),
        kpi_table(kpi_rows(snapshot)),
        period,
        [alert(warning) for warning in snapshot["warnings"]],
    )


def create_app(market_data: dict | None = None, load_error: str | None = None) -> Dash:
    app = Dash(__name__, title="MarketPulse - CAC 40")

    if market_data is None:
        message = (
            f"Unable to load the data: {load_error}. "
            "Check your connection or run again with --source sample."
        )
        app.layout = html.Div([header(), html.Div(alert(message, "error"), style=BODY)], style=PAGE)
        return app

    app.layout = html.Div(
        [
            header(market_data["source_label"], market_data["is_live"]),
            html.Div(
                [
                    controls(),
                    html.Div(
                        id="headline",
                        style={
                            **PANEL,
                            "fontSize": "19px",
                            "fontWeight": "bold",
                            "color": NAVY,
                            "borderLeft": f"6px solid {NAVY}",
                        },
                    ),
                    html.Div(
                        id="tiles", style={"display": "flex", "gap": "14px", "flexWrap": "wrap"}
                    ),
                    html.Div(id="alerts"),
                    html.Div(
                        [
                            dcc.Graph(id="comparison-graph", style={"height": "520px"}),
                            html.P(id="period-info", style={"fontSize": "13px", "color": GREY}),
                        ],
                        style=PANEL,
                    ),
                    html.Div(
                        [
                            html.H3("Performance indicators", style={"marginTop": 0}),
                            html.Div(id="kpi-table"),
                        ],
                        style=PANEL,
                    ),
                    methodology(),
                ],
                style=BODY,
            ),
        ],
        style=PAGE,
    )

    @app.callback(
        Output("comparison-graph", "figure"),
        Output("tiles", "children"),
        Output("headline", "children"),
        Output("kpi-table", "children"),
        Output("period-info", "children"),
        Output("alerts", "children"),
        Input("window", "value"),
        Input("view", "value"),
        Input("field", "value"),
    )
    def refresh(window, view, field):
        return update_dashboard(market_data, window, view, field)

    return app
