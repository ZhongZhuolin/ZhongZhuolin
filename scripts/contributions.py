"""Draw a year of GitHub contributions as weekly bars in assets/contributions-*.svg.

Needs only the Python standard library, plus GITHUB_LOGIN and GITHUB_TOKEN
in the environment.
"""
import json
import os
import urllib.request
from dataclasses import dataclass
from datetime import date

from look import WIDE, save_versions, svg_page

API_URL = "https://api.github.com/graphql"
CALENDAR_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""

HEIGHT = 140
TOTAL_Y, PLOT_TOP, PLOT_BOTTOM = 40, 56, 114
DIGIT_WIDTH = 16
PLOT_HEIGHT = PLOT_BOTTOM - PLOT_TOP
MONTH_NAME_SPACE = 36


@dataclass(frozen=True)
class Week:
    """One calendar week and how many contributions it had."""

    start: date
    total: int


def fetch_calendar(login, token):
    """Ask GitHub for the past year of contributions."""
    request = urllib.request.Request(
        API_URL,
        data=json.dumps({"query": CALENDAR_QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        answer = json.load(response)
    if answer.get("errors"):
        raise RuntimeError(f"GitHub refused the query: {answer['errors']}")
    return answer["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def weekly_totals(calendar):
    """Add up the days of each week."""
    return [
        Week(
            start=date.fromisoformat(week["contributionDays"][0]["date"]),
            total=sum(day["contributionCount"] for day in week["contributionDays"]),
        )
        for week in calendar["weeks"]
    ]


def short_date(day):
    """Write a date like 'Jun 8'."""
    return f"{day:%b} {day.day}"


def draw_total(weeks):
    """Draw the yearly total with its label beside it."""
    total = sum(week.total for week in weeks)
    noun = "contribution" if total == 1 else "contributions"
    return [
        f'<text class="ink total" x="-1" y="{TOTAL_Y}">{total:,}</text>',
        f'<text x="{len(f'{total:,}') * DIGIT_WIDTH + 6}" y="{TOTAL_Y}">{noun} in the past year</text>',
    ]


def draw_busiest(weeks, width):
    """Name the busiest week at the top right, in the color of its bar."""
    busiest = max(weeks, key=lambda week: week.total)
    if busiest.total == 0:
        return []
    words = f"{busiest.total:,} in the week of {short_date(busiest.start)}"
    return [f'<text class="peak" x="{width}" y="{TOTAL_Y}" text-anchor="end">{words}</text>']


def draw_weeks(weeks, spacing):
    """Draw a bar per active week and a dot per quiet one, with the busiest week highlighted."""
    busiest = max(weeks, key=lambda week: week.total)
    bar_width = round(spacing * 0.55, 1)
    parts = []
    for index, week in enumerate(weeks):
        x = index * spacing
        if week.total == 0:
            parts.append(f'<circle cx="{x + bar_width / 2:.1f}" cy="{PLOT_BOTTOM - 1}" r="1"/>')
            continue
        height = PLOT_HEIGHT * week.total / busiest.total
        y = PLOT_BOTTOM - height
        kind = "bar busiest" if week is busiest else "bar"
        parts.append(
            f'<rect class="{kind}" x="{x:.1f}" y="{y:g}" width="{bar_width}" height="{height:g}" '
            f'rx="{min(bar_width, height) / 2:g}"/>'
        )
    return parts


def draw_months(weeks, spacing, width):
    """Name the months that have room, dropping a short first month before a full one."""
    starts = [
        index for index, week in enumerate(weeks)
        if index == 0 or week.start.month != weeks[index - 1].start.month
    ]
    if len(starts) > 1 and starts[1] * spacing < MONTH_NAME_SPACE:
        starts.pop(0)
    parts = []
    next_free_x = 0
    for index in starts:
        x = index * spacing
        if next_free_x <= x <= width - MONTH_NAME_SPACE:
            parts.append(f'<text class="month" x="{x:.1f}" y="{PLOT_BOTTOM + 22}">{weeks[index].start:%b}</text>')
            next_free_x = x + MONTH_NAME_SPACE
    return parts


def render_chart(weeks, theme, width):
    """Return the whole chart as SVG text."""
    spacing = width / len(weeks)
    parts = [*draw_total(weeks), *draw_busiest(weeks, width), *draw_weeks(weeks, spacing), *draw_months(weeks, spacing, width)]
    style = f"""
    text {{ font-size: {14 if width == WIDE else 13}px }}
    .total {{ font-size: 28px; letter-spacing: -.04em }}
    .month {{ font-size: 12px }}
    .peak {{ fill: {theme.accent} }}
    .bar {{ fill: {theme.soft} }}
    .busiest {{ fill: {theme.accent} }}
    circle {{ fill: {theme.soft}; opacity: .6 }}"""
    return svg_page(theme, width, HEIGHT, "GitHub contributions per week", parts, style)


def main():
    """Fetch the latest numbers and save the chart."""
    weeks = weekly_totals(fetch_calendar(os.environ["GITHUB_LOGIN"], os.environ["GITHUB_TOKEN"]))
    save_versions("contributions", lambda theme, width: render_chart(weeks, theme, width))


if __name__ == "__main__":
    main()
