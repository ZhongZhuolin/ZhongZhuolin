"""Checks for the banner and the tech stack."""
import re
import xml.etree.ElementTree as ElementTree
from pathlib import Path

import pytest

from look import DARK, LIGHT, NARROW, WIDE
from static_panels import LINK_ICONS, STACK, render_banner, render_link, render_stack

SVG = "{http://www.w3.org/2000/svg}"
REPO = Path(__file__).parent.parent


@pytest.mark.parametrize("width", [WIDE, NARROW])
def test_every_tool_is_shown_inside_the_panel(width):
    root = ElementTree.fromstring(render_stack(LIGHT, width))
    shown = {node.text for node in root.iter(f"{SVG}text")}
    assert {tool for tools in STACK.values() for tool in tools} <= shown
    for pill in root.iter(f"{SVG}rect"):
        assert float(pill.get("x")) + float(pill.get("width")) <= width


@pytest.mark.parametrize("width", [WIDE, NARROW])
def test_pills_do_not_overlap(width):
    root = ElementTree.fromstring(render_stack(DARK, width))
    pills = [tuple(float(p.get(k)) for k in ("x", "y", "width")) for p in root.iter(f"{SVG}rect")]
    for (x, y, pill_width), (next_x, next_y, _) in zip(pills, pills[1:]):
        assert next_y > y or next_x >= x + pill_width


@pytest.mark.parametrize("width", [WIDE, NARROW])
def test_banner_shows_the_name_and_respects_reduced_motion(width):
    svg = render_banner(DARK, width)
    text = " ".join("".join(n.itertext()) for n in ElementTree.fromstring(svg).iter(f"{SVG}text"))
    assert "Walter Zhong" in text
    assert "Incoming SWE Intern at Northrop Grumman" in text
    assert "Computer Science at NJIT" in text
    assert "prefers-reduced-motion" in svg


@pytest.mark.parametrize("label", ["Instagram", "LinkedIn", "Email"])
def test_link_pill_shows_its_label_and_icon(label):
    root = ElementTree.fromstring(render_link(DARK, label))
    assert [node.text for node in root.iter(f"{SVG}text")] == [label]
    assert root.find(f".//{SVG}g[@class='icon']") is not None


def test_longer_labels_get_wider_pills():
    widths = [float(ElementTree.fromstring(render_link(LIGHT, label)).get("viewBox").split()[2]) for label in ("Email", "Instagram")]
    assert widths[0] < widths[1]


def test_readme_links_every_pill_and_every_image_exists():
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    for label in LINK_ICONS:
        assert re.search(rf'<a href="[^"]+"><picture>.*alt="{label}"></picture></a>', readme)
    images = re.findall(r'(?:src|srcset)="([^"]+)"', readme)
    assert [image for image in images if not (REPO / image).exists()] == []
