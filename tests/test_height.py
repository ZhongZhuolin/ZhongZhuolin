"""Checks that the whole README stays short enough to read without much scrolling."""
import pytest

from contributions import HEIGHT as CHART_HEIGHT
from look import DARK, NARROW, WIDE
from static_panels import render_banner, render_stack


def height_of(svg):
    """Read the height from the SVG's viewBox."""
    return float(svg.split('viewBox="')[1].split('"')[0].split()[3])


@pytest.mark.parametrize("width, limit", [(WIDE, 420), (NARROW, 560)])
def test_graphics_stay_short(width, limit):
    assert height_of(render_banner(DARK, width)) + height_of(render_stack(DARK, width)) + CHART_HEIGHT <= limit
