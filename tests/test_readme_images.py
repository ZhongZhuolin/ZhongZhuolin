"""Checks how the README picks between desktop, phone, light and dark graphics."""
import re
from pathlib import Path

README = (Path(__file__).parent.parent / "README.md").read_text(encoding="utf-8")


def test_desktop_comes_first_among_dark_graphics():
    """With a fixed dark theme, GitHub ignores the size rule and uses the first dark source."""
    pictures = [p for p in re.findall(r"<picture>.*?</picture>", README, re.S) if "-narrow" in p]
    assert len(pictures) == 3
    for picture in pictures:
        dark = re.findall(r'media="[^"]*prefers-color-scheme: dark\)" srcset="([^"]+)"', picture)
        assert dark[0].endswith("-dark-wide.svg") and dark[1].endswith("-dark-narrow.svg")


def test_phone_screens_skip_the_desktop_graphic():
    assert README.count('media="(min-width: 601px) and (prefers-color-scheme: dark)"') == 3
