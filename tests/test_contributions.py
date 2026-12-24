"""Checks for the weekly contributions chart."""
import xml.etree.ElementTree as ElementTree
from datetime import date, timedelta

import pytest

from contributions import Week, render_chart, weekly_totals
from look import DARK, NARROW, WIDE

SVG = "{http://www.w3.org/2000/svg}"


def year_of(totals, start=date(2026, 1, 4)):
    """Build consecutive weeks with the given totals."""
    return [Week(start + timedelta(weeks=i), total) for i, total in enumerate(totals)]


def draw(weeks, width=WIDE):
    """Render and parse the chart."""
    return ElementTree.fromstring(render_chart(weeks, DARK, width))


def bars_in(root):
    """Return every bar, including the highlighted one."""
    return [node for node in root.iter(f"{SVG}rect") if "bar" in node.get("class", "").split()]


def words_in(root):
    """Return the visible texts."""
    return ["".join(node.itertext()) for node in root.iter(f"{SVG}text")]


def test_days_are_added_up_per_week():
    calendar = {"weeks": [
        {"contributionDays": [{"date": "2026-06-07", "contributionCount": 2},
                              {"date": "2026-06-08", "contributionCount": 5}]},
        {"contributionDays": [{"date": "2026-06-14", "contributionCount": 0}]},
    ]}
    assert weekly_totals(calendar) == [Week(date(2026, 6, 7), 7), Week(date(2026, 6, 14), 0)]


def test_bar_height_matches_the_total():
    full, half = bars_in(draw(year_of([40, 20])))
    assert float(full.get("height")) == 2 * float(half.get("height"))


def test_quiet_weeks_get_a_dot_instead_of_a_bar():
    root = draw(year_of([0, 3, 0]))
    assert len(bars_in(root)) == 1
    assert len(list(root.iter(f"{SVG}circle"))) == 2


def test_only_the_busiest_week_is_highlighted_and_named():
    root = draw(year_of([1, 9, 2]))
    assert [bar.get("class") for bar in bars_in(root)] == ["bar", "bar busiest", "bar"]
    assert "9 in the week of Jan 11" in words_in(root)


def test_total_is_shown_with_the_right_noun():
    assert {"12", "contributions in the past year"} <= set(words_in(draw(year_of([1, 9, 2]))))
    assert "contribution in the past year" in words_in(draw(year_of([1])))


def test_empty_year_still_draws():
    root = draw(year_of([0] * 53))
    assert bars_in(root) == []
    assert not any("week of" in words for words in words_in(root))


def test_leftover_days_of_an_old_month_do_not_hide_the_next_month():
    words = words_in(draw(year_of([1] * 53, start=date(2025, 12, 21))))
    assert words.index("Jan") < words.index("Feb")
    assert "Dec" not in words[: words.index("Jan")]


@pytest.mark.parametrize("width", [WIDE, NARROW])
def test_bars_stay_inside_and_month_names_do_not_touch(width):
    root = draw(year_of([100_000] * 54, start=date(2025, 12, 21)), width)
    for bar in bars_in(root):
        assert 0 <= float(bar.get("x")) and float(bar.get("x")) + float(bar.get("width")) <= width
        assert float(bar.get("y")) >= 0
    months = [float(node.get("x")) for node in root.iter(f"{SVG}text") if node.get("class") == "month"]
    assert all(later - earlier >= 32 for earlier, later in zip(months, months[1:]))
    assert months[-1] + 26 <= width
