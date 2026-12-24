"""Draw the banner, the link pills and the tech stack.

Run by hand after changing them:  pip install "fonttools[woff]" && python scripts/static_panels.py
"""
from functools import cache

from fontTools.ttLib import TTFont

from look import ASSETS, DARK, FONT_PATH, LIGHT, WIDE, halo_gradient, save_versions, svg_page

STACK = {
    "Languages": ["Python", "C++", "C", "Java", "C#", "TypeScript", "JavaScript", "Bash"],
    "Web and backend": ["React", "Next.js", "Tailwind CSS", "FastAPI", "PostgreSQL", "Supabase", "SQLite"],
    "Hardware and 3D": ["Raspberry Pi", "Arduino", "Unity", "Blender"],
    "Tools": ["Claude API", "Vitest", "Playwright", "Git", "Linux", "Cloudflare"],
}

# Line icons on a 24 by 24 grid, from Lucide (https://lucide.dev, ISC License).
LINK_ICONS = {
    "Instagram": '<rect x="2" y="2" width="20" height="20" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.5 6.5h.01"/>',
    "LinkedIn": '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-4 0v7h-4v-7a6 6 0 0 1 6-6z"/>'
                '<rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/>',
    "Email": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
}
LINK_HEIGHT, LINK_PADDING, ICON_SIZE, ICON_GAP = 30, 11, 14, 6

ABOUT_LINES = ("Incoming SWE Intern at Northrop Grumman", "Computer Science at NJIT")

PILL_FONT_SIZE, PILL_HEIGHT, PILL_PADDING, PILL_GAP = 14, 26, 11, 6
LABEL_COLUMN, LABEL_ROW, GROUP_GAP = 140, 20, 8

RING_STYLE = """
    .light { animation: turn 24s linear infinite }
    @keyframes turn { to { transform: rotate(360deg) } }
    @media (prefers-reduced-motion: reduce) { .light { animation: none } }"""


@cache
def letter_widths():
    """Read how wide each letter of the font is, as a share of the font size."""
    font = TTFont(FONT_PATH)
    units = font["head"].unitsPerEm
    return {chr(code): font["hmtx"][glyph][0] / units for code, glyph in font.getBestCmap().items()}


def text_width(text, font_size):
    """Return the width of the text in pixels."""
    return font_size * sum(letter_widths()[letter] for letter in text)


def draw_ring(theme, center_x, center_y, radius):
    """Draw a thin ring with a soft light that slowly travels around it."""
    circle = f'<circle r="{radius}" fill="none"'
    return [
        f'<defs>{halo_gradient(2 * radius).replace("x2=", f"""gradientTransform="translate({-radius})" x2=""")}'
        f'<linearGradient id="fade" x1="1" x2="0" y1="0" y2="1"><stop stop-color="#fff"/>'
        f'<stop offset=".75" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<mask id="arc" maskUnits="userSpaceOnUse" x="{-2 * radius}" y="{-2 * radius}" width="{4 * radius}" height="{4 * radius}">'
        f'<circle r="{1.6 * radius:g}" fill="url(#fade)"/></mask>'
        f'<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{radius / 9:.1f}"/></filter></defs>',
        f'<g transform="translate({center_x} {center_y})">',
        f'{circle} stroke="{theme.line}"/>',
        '<g class="light"><g mask="url(#arc)">',
        f'{circle} stroke="url(#halo)" stroke-width="{radius / 9:.1f}" opacity=".7" filter="url(#glow)"/>',
        f'{circle} stroke="url(#halo)" stroke-width="2.5"/>',
        "</g></g></g>",
    ]


def render_banner(theme, width):
    """Return the name next to the ring; phones get a smaller name."""
    if width == WIDE:
        height, font_size, ring = 140, 56, (812, 70, 48)
        about_y, line_gap = 92, 24
    else:
        height, font_size, ring = 112, 44, (352, 56, 34)
        about_y, line_gap = 72, 22
    name = f'<text class="ink name" x="-3" y="{about_y - 32}">Walter Zhong</text>'
    about = [f'<text class="about" y="{about_y + i * line_gap}">{line}</text>' for i, line in enumerate(ABOUT_LINES)]
    style = f"""
    .name {{ font-size: {font_size}px; letter-spacing: -.045em }}
    .about {{ font-size: {17 if width == WIDE else 15}px }}{RING_STYLE}"""
    return svg_page(theme, width, height, ", ".join(["Walter Zhong", *ABOUT_LINES]), [*draw_ring(theme, *ring), name, *about], style)


def render_link(theme, label):
    """Return one link as a pill with its icon and the halo light on its rim."""
    text_x = LINK_PADDING + ICON_SIZE + ICON_GAP
    width = round(text_x + text_width(label, PILL_FONT_SIZE) + LINK_PADDING)
    icon_y = (LINK_HEIGHT - ICON_SIZE) / 2
    parts = [
        f"<defs>{halo_gradient(width)}</defs>",
        f'<rect class="rim" x="1" y="1" width="{width - 2}" height="{LINK_HEIGHT - 2}" rx="{LINK_HEIGHT // 2 - 1}"/>',
        f'<g class="icon" transform="translate({LINK_PADDING} {icon_y:g}) scale({ICON_SIZE / 24:.4f})">{LINK_ICONS[label]}</g>',
        f'<text class="ink" x="{text_x}" y="20">{label}</text>',
    ]
    style = f"""
    text {{ font-size: {PILL_FONT_SIZE}px }}
    .rim {{ fill: none; stroke: url(#halo); stroke-width: 1.5 }}
    .icon {{ fill: none; stroke: {theme.soft}; stroke-width: 2.25; stroke-linecap: round; stroke-linejoin: round }}"""
    return svg_page(theme, width, LINK_HEIGHT, label, parts, style)


def save_links():
    """Save each link pill for both themes, like assets/link-email-dark.svg."""
    for theme in (LIGHT, DARK):
        for label in LINK_ICONS:
            (ASSETS / f"link-{label.lower()}-{theme.name}.svg").write_text(render_link(theme, label), encoding="utf-8")


def render_stack(theme, width):
    """Return the tools as rows of pills; phones get the group name above its row."""
    pills_left, label_height = (LABEL_COLUMN, 0) if width == WIDE else (1, LABEL_ROW)
    parts = [f"<defs>{halo_gradient(width)}</defs>"]
    y = 1
    for group, tools in STACK.items():
        parts.append(f'<text y="{y + (18 if width == WIDE else 13)}">{group}</text>')
        x, y = pills_left, y + label_height
        for tool in tools:
            pill_width = round(text_width(tool, PILL_FONT_SIZE) + 2 * PILL_PADDING)
            if x + pill_width > width - 1:
                x, y = pills_left, y + PILL_HEIGHT + PILL_GAP
            parts.append(f'<rect class="pill" x="{x}" y="{y}" width="{pill_width}" height="{PILL_HEIGHT}" rx="{PILL_HEIGHT // 2}"/>')
            parts.append(f'<text class="ink" x="{x + pill_width / 2:g}" y="{y + 18}" text-anchor="middle">{tool}</text>')
            x += pill_width + PILL_GAP
        y += PILL_HEIGHT + GROUP_GAP
    style = f"\n    text {{ font-size: {PILL_FONT_SIZE}px }}\n    .pill {{ fill: none; stroke: url(#halo); stroke-opacity: .55 }}"
    return svg_page(theme, width, y - GROUP_GAP + 1, "Tech stack", parts, style)


if __name__ == "__main__":
    save_versions("banner", render_banner)
    save_links()
    save_versions("stack", render_stack)
