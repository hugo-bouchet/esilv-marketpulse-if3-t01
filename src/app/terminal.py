from app.snapshot import headline

GREEN, RED, BOLD, RESET = "\033[32m", "\033[31m", "\033[1m", "\033[0m"


def format_pct(value: float) -> str:
    return f"{value:+.2f}%"


def format_points(value: float) -> str:
    return f"{value:+.2f} pts"


def paint(text: str, value: float | None, color: bool) -> str:
    if not color or not value:
        return text
    return f"{GREEN if value > 0 else RED}{text}{RESET}"


def render_snapshot(snapshot: dict, color: bool = False) -> str:
    benchmark = snapshot["benchmark"]
    title = "=== MarketPulse: Renault and TotalEnergies vs the CAC 40 ==="
    lines = [
        f"{BOLD}{title}{RESET}" if color else title,
        "",
        f"Source     : {snapshot['source_label']}",
        f"Period     : {snapshot['start_date']} -> {snapshot['end_date']} "
        f"({snapshot['window_label']}, {snapshot['observations']} common sessions)",
        f"Frequency  : {snapshot['frequency']}",
        f"Price      : {snapshot['field_label']}",
        "",
        f"{'Asset':<22}{'Last price':>18}{'Period return':>16}{'Gap vs ' + benchmark:>18}",
    ]
    for ticker in [*snapshot["instruments"], benchmark]:
        item = snapshot["series"][ticker]
        gap = item["relative_performance"]
        last = f"{item['last_price']:.2f} {item['unit']}"
        gap_text = "benchmark" if gap is None else format_points(gap)
        lines.append(
            f"{item['name'] + ' (' + ticker + ')':<22}{last:>18}"
            + paint(f"{format_pct(item['period_return']):>16}", item["period_return"], color)
            + paint(f"{gap_text:>18}", gap, color)
        )
    lines += ["", f"Verdict    : {headline(snapshot)}"]
    if snapshot["warnings"]:
        lines += ["", "Warnings:"]
        lines += [f"  - {warning}" for warning in snapshot["warnings"]]
    return "\n".join(lines)
