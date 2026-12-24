"""The shared look of every README graphic: colors, type, sizes and file names.

Inspired by Cult UI's Halo components: thin rounded shapes and one soft light on the rim.
"""
from base64 import b64encode
from dataclasses import dataclass
from pathlib import Path

ASSETS = Path(__file__).parent.parent / "assets"
FONT_PATH = Path(__file__).parent / "font" / "geist-400.woff2"

WIDE, NARROW = 880, 400
SIZES = {"wide": WIDE, "narrow": NARROW}

HALO_COLORS = ("#34507f", "#5479b0", "#7fa0cc", "#a9c2de")


@dataclass(frozen=True)
class Theme:
    """Colors for one GitHub theme."""

    name: str
    ink: str
    soft: str
    line: str
    accent: str


LIGHT = Theme("light", ink="#1a1d22", soft="#5f6772", line="#d0d5dc", accent="#3f659f")
DARK = Theme("dark", ink="#f0f3f7", soft="#929ba7", line="#363c45", accent="#8fb3e0")


def halo_gradient(width):
    """Return the navy to icy blue light, stretched over the given width."""
    last = len(HALO_COLORS) - 1
    stops = "".join(f'<stop offset="{i / last:.2f}" stop-color="{color}"/>' for i, color in enumerate(HALO_COLORS))
    return f'<linearGradient id="halo" gradientUnits="userSpaceOnUse" x2="{width}">{stops}</linearGradient>'


def svg_page(theme, width, height, title, parts, style=""):
    """Wrap drawing parts in a see-through SVG that carries its own font."""
    font = b64encode(FONT_PATH.read_bytes()).decode()
    body = "\n  ".join(parts)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height:g}" role="img">
  <title>{title}</title>
  <style>
    @font-face {{ font-family: Geist; src: url(data:font/woff2;base64,{font}) }}
    text {{ font: 15px Geist, system-ui, sans-serif; fill: {theme.soft} }}
    .ink {{ fill: {theme.ink} }}{style}
  </style>
  {body}
</svg>
"""


def save_versions(name, render):
    """Save a graphic for both themes and both sizes, like assets/stack-dark-wide.svg."""
    for theme in (LIGHT, DARK):
        for size, width in SIZES.items():
            (ASSETS / f"{name}-{theme.name}-{size}.svg").write_text(render(theme, width), encoding="utf-8")
