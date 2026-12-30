"""Shared typography and light/dark colours for the page and pixel art."""

from urllib.parse import quote_plus

from adapters.outbound.pixel_icons import PALETTE

FONT = "Source Serif 4"
FONT_URL = (
    f"https://fonts.googleapis.com/css2?family={quote_plus(FONT)}"
    ":ital,wght@0,400;0,500;0,600;1,400&display=swap"
)

# Light, dark. The same ink draws the type and pixel outlines.
COLOURS = {
    "bg": ("#faf5eb", "#181b20"),
    "ink": ("#252931", "#eeeae1"),
    "muted": ("#60636a", "#abaeb5"),
    "rule": ("#e4dac8", "#373c45"),
    "link": ("#284f82", "#97bbe7"),
    "paper": ("#fffdf7", "#2b3039"),
    "blue": ("#496fa2", "#7096c9"),
    "sky": ("#b6cce6", "#90afd5"),
    "gold": ("#dcae48", "#dfb653"),
    "honey": ("#f2dfa9", "#efdaa0"),
    "green": ("#599c69", "#75ae78"),
    "red": ("#c85550", "#df7067"),
    "brown": ("#b18a62", "#b78e66"),
}

# Fixed fills retain their own contrast (e.g. chalk on a board).
FIXED = {
    "white": "#ffffff",
    "walnut": "#845d42",
    "chalkboard": "#193b33",
}

# Keep the trained slider's class names while sharing colours across icons.
ALIASES = {
    "scholar": "blue",
    "scholarlight": "sky",
    "cream": "honey",
    "terminalbg": "chalkboard",
    "terminalgreen": "green",
}


def stylesheet() -> str:
    light = {name: day for name, (day, _) in COLOURS.items()}
    dark = {name: night for name, (_, night) in COLOURS.items()}

    def variables(colours: dict[str, str]) -> str:
        return "\n".join(f"  --{name}: {value};" for name, value in colours.items())

    # Both the static SVGs and slider redraws use these classes.
    fills = "\n".join(
        f".ic-{name} {{ fill: var(--{ALIASES.get(name, name)}); }}" for name in PALETTE.values()
    )
    return f"""
:root {{
  --font: '{FONT}', Georgia, 'Times New Roman', serif;
  --size-title: 2.1rem;
  --size-section: 1.3rem;
  --size-body: 1.0625rem;
  --size-content: 1rem;
  --size-small: 0.9375rem;
  --size-caption: 0.8125rem;
  --heading-weight: 600;
{variables(light | FIXED)}
}}
@media (prefers-color-scheme: dark) {{
  :root {{
{variables(dark)}
  }}
}}
@media (max-width: 600px) {{
  :root {{ --size-title: 1.75rem; --size-body: var(--size-content); }}
}}
{fills}
"""
