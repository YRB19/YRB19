"""Display lettering drawn as outlines. GitHub strips web fonts from README images, so names set as <text> fall back to
whatever the visitor has installed; outlines look the same everywhere. Glyph data: lettering.json (Anybody, SIL OFL 1.1)."""
import json
from pathlib import Path

from .base import num

GLYPHS = json.loads(Path(__file__).with_name("lettering.json").read_text(encoding="utf-8"))["glyphs"]
MISSING = "?"


def _glyph(c: str):
    return GLYPHS.get(c) or GLYPHS[MISSING]


def width(s: str, size: float) -> float:
    return sum(_glyph(c)[0] for c in s) * size / 1000


def fit(s: str, size: float, max_w: float, min_size: float = 24) -> tuple[str, float]:
    """Shrink to fit, then truncate once the minimum size is reached."""
    while size > min_size and width(s, size) > max_w:
        size -= 1
    if width(s, size) > max_w:
        while s and width(s + "...", size) > max_w:
            s = s[:-1]
        s = s.rstrip() + "..."
    return s, size


def draw(s: str, x: float, y: float, size: float, fill: str) -> str:
    """`s` with its baseline at y, as one group of paths."""
    out, cur = [], 0
    for c in s:
        adv, d = _glyph(c)
        if d:
            out.append(f'<path transform="translate({cur} 0)" d="{d}"/>')
        cur += adv
    return f'<g transform="translate({num(x)} {num(y)}) scale({size / 1000:.4f})" fill="{fill}">{"".join(out)}</g>'
