"""Tiny 16x16 pixel-art icons rendered as inline, theme-aware SVG.

Each icon is authored as a small character grid (at most 16x16) and padded,
centred, onto a 16x16 canvas. Characters index :data:`PALETTE`; ``.`` is
transparent. Colours are not hard-coded: every palette entry becomes a CSS
class (``ic-<char>``) whose fill is a custom property, so the icons follow the
page's light/dark theme. Icons are decorative (``aria-hidden``).
"""

from __future__ import annotations

import json
from pathlib import Path

SIZE = 16

# char -> CSS class suffix. Actual colours live in the page stylesheet.
PALETTE: dict[str, str] = {
    "k": "ink",  # outline
    "w": "paper",  # light fill (inverts in dark mode)
    "a": "blue",  # accent
    "l": "sky",  # light accent
    "y": "gold",
    "g": "green",
    "r": "red",
    "n": "brown",
    "h": "honey",  # light gold
    "s": "scholar",
    "c": "scholarlight",
    "x": "white",  # pure white (fixed in both themes)
    "p": "cream",  # chessboard colours stay warm in both themes
    "t": "walnut",
    "v": "terminalbg",
    "e": "terminalgreen",
    "d": "chalkboard",
}

# Fixed colours used by the official logos. They extend the hand-drawn
# vocabulary so the latent codec can represent every icon with one alphabet.
EXTRA_COLOURS: dict[str, str] = {
    "L": "#0077b5",  # LinkedIn blue
    "O": "#a6ce39",  # ORCID green
    "B": "#081282",  # Bath navy
    "T": "#c4d8ef",  # Bath light blue
    "R": "#fbf4f5",  # Bristol near-white
    "S": "#c35461",  # Bristol maroon
    "H": "#006af6",  # Hartley electric blue
}

_LOGO_SYMBOLS: dict[str, str] = {
    "ink": "k",
    "#ffffff": "x",
    **{colour: symbol for symbol, colour in EXTRA_COLOURS.items()},
}


# Hand-drawn character grids, centred by grid().
_ART: dict[str, list[str]] = json.loads(Path(__file__).with_name("icons.json").read_text())

# Fallback icons for section headings / items with no (or an unknown) icon.
DEFAULT_ICON = "chip"
LINK_ICONS: dict[str, str] = {
    "email": "mail",
    "cv": "doc",
    "scholar": "scholar",
    "orcid": "orcid",
    "github": "github",
    "linkedin": "linkedin",
}
SECTION_ICONS: dict[str, str] = {
    "publications": "book",
    "research": "chalkboard",
    "education": "certificate",
    "experience": "briefcase",
    "projects": "canvas",
    "skills": "chip",
}


_LOGO_PATH = Path(__file__).with_name("logo_pixels.json")


def _load_logos() -> dict[str, dict]:
    if not _LOGO_PATH.exists():
        return {}
    return json.loads(_LOGO_PATH.read_text())


# Official logos converted by scripts/logos_to_pixels.py (see assets/logos/).
LOGOS: dict[str, dict] = _load_logos()


def icon_names() -> list[str]:
    """Hand-drawn icons (character grids)."""
    return sorted(_ART)


def logo_names() -> list[str]:
    return sorted(LOGOS)


def all_icon_names() -> list[str]:
    return sorted({*_ART, *LOGOS})


def grid(name: str) -> list[str]:
    """Return a hand-drawn icon as exactly ``SIZE`` rows of ``SIZE`` characters."""
    art = _ART[name]
    width = len(art[0])
    if any(len(row) != width for row in art):
        raise ValueError(f"icon {name!r} has ragged rows")
    if width > SIZE or len(art) > SIZE:
        raise ValueError(f"icon {name!r} is larger than {SIZE}x{SIZE}")
    left = (SIZE - width) // 2
    top = (SIZE - len(art)) // 2
    rows = ["." * SIZE] * top
    rows += ["." * left + row + "." * (SIZE - width - left) for row in art]
    rows += ["." * SIZE] * (SIZE - len(rows))
    return rows


def symbol_grid(name: str) -> list[str]:
    """Any icon (hand-drawn or logo) on the codec's shared symbol alphabet.

    Hand-drawn icons already use :data:`PALETTE`; logos are translated from
    their fixed brand colours into the matching symbol (see
    :data:`EXTRA_COLOURS`).  The result is what ``scripts/train_icons.py``
    learns and what the client-side decoder reproduces at its anchors.
    """
    if name in LOGOS:
        palette = LOGOS[name]["palette"]
        return [
            "".join("." if ch == "." else _LOGO_SYMBOLS[palette[ch]] for ch in row)
            for row in LOGOS[name]["rows"]
        ]
    return grid(name)


def paint() -> dict[str, dict[str, str]]:
    """Map each non-transparent symbol to how it is painted in the SVG."""
    out = {symbol: {"class": f"ic-{suffix}"} for symbol, suffix in PALETTE.items()}
    out.update({symbol: {"fill": colour} for symbol, colour in EXTRA_COLOURS.items()})
    return out


def _runs(rows: list[str]) -> dict[str, list[str]]:
    paths: dict[str, list[str]] = {}
    for y, row in enumerate(rows):
        x = 0
        while x < SIZE:
            ch = row[x]
            if ch == ".":
                x += 1
                continue
            start = x
            while x < SIZE and row[x] == ch:
                x += 1
            paths.setdefault(ch, []).append(f"M{start} {y}h{x - start}v1h-{x - start}z")
    return paths


_ATTRIBUTES = {
    symbol: f'{attr}="{value}"' for symbol, rule in paint().items() for attr, value in rule.items()
}


def svg(name: str | None, fallback: str = DEFAULT_ICON) -> str:
    """Inline decorative SVG for ``name`` (unknown names use ``fallback``)."""
    key = name if name in _ART or name in LOGOS else fallback
    body = "".join(
        f'<path {_ATTRIBUTES[ch]} d="{"".join(segs)}"/>'
        for ch, segs in _runs(symbol_grid(key)).items()
    )
    return (
        f'<svg class="pix" data-pix="{key}" viewBox="0 0 16 16" '
        'shape-rendering="crispEdges" '
        f'aria-hidden="true" focusable="false">{body}</svg>'
    )
