"""Plotly figures and KPI rows. Only presentation here, the numbers come from the snapshot."""

import plotly.graph_objects as go

VIEWS = {
    "base_100": {"label": "Base 100", "axis": "Base 100 (first day = 100)", "reference": 100},
    "cumulative": {"label": "Cumulative return (%)", "axis": "Return (%)", "reference": 0},
    "relative": {
        "label": "Performance gap vs CAC 40 (pts)",
        "axis": "Gap (percentage points)",
        "reference": 0,
    },
    "daily_returns": {"label": "Daily returns (%)", "axis": "Return (%)", "reference": 0},
}
END_LABELS = {"base_100": "{:.1f}", "cumulative": "{:+.1f}%", "relative": "{:+.1f} pts"}
COLORS = {"RNO": "#F2A900", "TTE": "#D7263D", "CAC40": "#1F3B73"}
FONT = "Segoe UI, Helvetica, Arial, sans-serif"
KPI_COLUMNS = [
    {"name": "Asset", "id": "asset"},
    {"name": "Role", "id": "role"},
    {"name": "Last price", "id": "last_price"},
    {"name": "Return over the period", "id": "performance"},
    {"name": "Gap vs CAC 40", "id": "gap"},
    {"name": "Verdict", "id": "verdict"},
]


def ordered_tickers(snapshot: dict) -> list[str]:
    return [*snapshot["instruments"], snapshot["benchmark"]]


def series_for_view(snapshot: dict, ticker: str, view: str) -> tuple[list, list] | None:
    item = snapshot["series"][ticker]
    dates = snapshot["dates"]
    if view == "relative":
        # the index has no gap with itself, the zero line already shows it
        return None if item["relative_series"] is None else (dates, item["relative_series"])
    if view == "daily_returns":
        return dates[1:], item["daily_returns"]  # n prices give n-1 returns
    return dates, item[view]


def comparison_figure(snapshot: dict, view: str = "base_100") -> go.Figure:
    if view not in VIEWS:
        raise ValueError(f"Unknown view: {view}")
    figure = go.Figure()
    for ticker in ordered_tickers(snapshot):
        points = series_for_view(snapshot, ticker, view)
        if points is None:
            continue
        x_values, y_values = points
        item = snapshot["series"][ticker]
        color = COLORS.get(ticker)
        figure.add_trace(
            go.Scatter(
                x=x_values,
                y=y_values,
                mode="lines",
                name=f"{item['name']} ({ticker})",
                line={"color": color, "width": 3 if ticker == snapshot["benchmark"] else 2},
            )
        )
        if view in END_LABELS:
            figure.add_annotation(
                x=x_values[-1],
                y=y_values[-1],
                text=f"<b>{ticker} {END_LABELS[view].format(y_values[-1])}</b>",
                xanchor="left",
                xshift=6,
                showarrow=False,
                font={"color": color, "size": 12},
            )
    figure.add_hline(y=VIEWS[view]["reference"], line_dash="dot", line_color="grey")
    figure.update_layout(
        title=f"{VIEWS[view]['label']} - from {snapshot['start_date']} to {snapshot['end_date']}",
        xaxis_title="Date (sessions common to the three series)",
        yaxis_title=VIEWS[view]["axis"],
        hovermode="x unified",
        template="plotly_white",
        font={"family": FONT},
        legend={"orientation": "h", "y": -0.2},
        margin={"l": 60, "r": 110, "t": 60, "b": 60},
    )
    return figure


def empty_figure(message: str) -> go.Figure:
    figure = go.Figure()
    figure.add_annotation(text=message, x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False)
    figure.update_layout(
        template="plotly_white", xaxis={"visible": False}, yaxis={"visible": False}
    )
    return figure


def verdict(gap: float | None) -> str:
    if gap is None:
        return "-"
    if gap > 0:
        return "Outperforms"
    if gap < 0:
        return "Underperforms"
    return "In line"


def kpi_rows(snapshot: dict) -> list[dict]:
    rows = []
    for ticker in ordered_tickers(snapshot):
        item = snapshot["series"][ticker]
        gap = item["relative_performance"]
        rows.append(
            {
                "asset": f"{item['name']} ({ticker})",
                "role": "Benchmark index" if gap is None else "Instrument",
                "last_price": f"{item['last_price']:.2f} {item['unit']}",
                "performance": f"{item['period_return']:+.2f}%",
                "gap": "benchmark" if gap is None else f"{gap:+.2f} pts",
                "verdict": verdict(gap),
            }
        )
    return rows
