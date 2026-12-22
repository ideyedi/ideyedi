"""Draw monthly GitHub contributions as light and dark SVG charts.

Usage: activity_chart.py CALENDAR_JSON OUTPUT_DIR
"""

import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

WIDTH, HEIGHT = 560, 190
LEFT, RIGHT, TOP, BOTTOM = 34, 6, 44, 26
MONTHS = 12
BAR = 24
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
TITLE = "Contributions per month, last 12 months"
THEMES = {
    "light": {"bar": "#257de0", "title": "#1f2328", "label": "#59636e", "grid": "#d1d9e0"},
    "dark": {"bar": "#338ced", "title": "#f0f6fc", "label": "#9198a1", "grid": "#3d444d"},
}


def monthly_totals(payload):
    calendar = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    totals = Counter()
    for week in calendar["weeks"]:
        for day in week["contributionDays"]:
            totals[date.fromisoformat(day["date"]).replace(day=1)] += day["contributionCount"]
    return sorted(totals.items())[-MONTHS:]


def axis_step(peak):
    scale = 1
    while True:
        for base in (1, 2, 5):
            if base * scale * 3 >= peak:
                return base * scale
        scale *= 10


def column(x, y, width, height):
    radius = min(4, height, width / 2)
    return (
        f"M{x:.1f} {y + height:.1f}V{y + radius:.1f}q0 {-radius:.1f} {radius:.1f} {-radius:.1f}"
        f"h{width - 2 * radius:.1f}q{radius:.1f} 0 {radius:.1f} {radius:.1f}V{y + height:.1f}z"
    )


def render(months, theme):
    peak = max(total for _, total in months)
    step = axis_step(peak)
    top = step * 3
    baseline = HEIGHT - BOTTOM
    plot_height = baseline - TOP
    slot = (WIDTH - LEFT - RIGHT) / len(months)

    def text(x, y, value, anchor, color, size=12, weight=400):
        return (
            f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" fill="{color}" '
            f'font-size="{size}" font-weight="{weight}">{value}</text>'
        )

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'width="{WIDTH}" height="{HEIGHT}" role="img" font-family="{FONT}">',
        f"<title>{TITLE}</title>",
        text(0, 16, TITLE, "start", theme["title"], 14, 600),
    ]
    for value in range(0, top + 1, step):
        y = baseline - plot_height * value / top
        parts.append(
            f'<line x1="{LEFT}" x2="{WIDTH - RIGHT}" y1="{y:.1f}" y2="{y:.1f}" stroke="{theme["grid"]}"/>'
        )
        parts.append(text(LEFT - 8, y + 4, value, "end", theme["label"]))
    for index, (month, total) in enumerate(months):
        center = LEFT + slot * (index + 0.5)
        if total:
            height = plot_height * total / top
            bar = column(center - BAR / 2, baseline - height, BAR, height)
            parts.append(f'<path fill="{theme["bar"]}" d="{bar}"/>')
        parts.append(text(center, HEIGHT - 6, f"{month:%b}", "middle", theme["label"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    source, output = Path(sys.argv[1]), Path(sys.argv[2])
    months = monthly_totals(json.loads(source.read_text(encoding="utf-8")))
    output.mkdir(parents=True, exist_ok=True)
    for name, theme in THEMES.items():
        (output / f"activity-{name}.svg").write_text(render(months, theme), encoding="utf-8")
    print(f"{sum(total for _, total in months)} contributions in {len(months)} months")


if __name__ == "__main__":
    main()
