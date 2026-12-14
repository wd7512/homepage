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
    "link-hover": ("#17365e", "#c4daf4"),
    "paper": ("#fffdf7", "#2b3039"),
    "blue": ("#496fa2", "#7096c9"),
    "sky": ("#b6cce6", "#90afd5"),
    "gold": ("#dcae48", "#dfb653"),
    "honey": ("#f3dc94", "#eed58a"),
    "green": ("#589260", "#75ae78"),
    "red": ("#c85550", "#df7067"),
    "brown": ("#b18a62", "#b78e66"),
}

# Fixed fills retain their own contrast (e.g. chalk on a board).
FIXED = {
    "scholar": "#4285f4",
    "scholarlight": "#a1c2fa",
    "white": "#ffffff",
    "cream": "#f1dfbd",
    "walnut": "#845d42",
    "terminalbg": "#14231e",
    "terminalgreen": "#60df91",
    "chalkboard": "#285848",
}


def stylesheet() -> str:
    light = {name: day for name, (day, _) in COLOURS.items()}
    dark = {name: night for name, (_, night) in COLOURS.items()}

    def variables(colours: dict[str, str]) -> str:
        return "\n".join(f"  --{name}: {value};" for name, value in colours.items())

    # Both the static SVGs and slider redraws use these classes.
    fills = "\n".join(f".ic-{name} {{ fill: var(--{name}); }}" for name in PALETTE.values())
    return f"""
:root {{
  --font: '{FONT}', Georgia, 'Times New Roman', serif;
  --body-size: 17px;
  --heading-weight: 600;
{variables(light | FIXED)}
}}
@media (prefers-color-scheme: dark) {{
  :root {{
{variables(dark)}
  }}
}}
@media (max-width: 600px) {{
  :root {{ --body-size: 16px; }}
}}
{fills}
"""
