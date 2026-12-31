"""Project plate: a flat colour poster with a drawing of what the project does, its name and one line about it.
Drawn at phone width (432) and, for the lead project, also as a wide version for desktop. Each plate is its own image so
the README can link it to its repository."""
from . import lettering, motifs
from .base import W, css, esc, num, text, wrap_text

WIDE = 880
HEIGHT = 312
WIDE_HEIGHT = 280
M = 24


def title(m: dict) -> str:
    return m["title"]


def alt(m: dict) -> str:
    return f"{m['title']}: {m['tagline']}" if m.get("tagline") else m["title"]


def _balanced(s: str, size: float, col: float, most: int) -> list[str]:
    """Wrap to the fewest lines, then narrow the column while that count holds, so no line is left with a single word."""
    best = wrap_text(s, size, col, most)
    while len(best) > 1 and col > 160:
        col -= 8
        trial = wrap_text(s, size, col, most)
        if len(trial) != len(best) or " ".join(trial) != " ".join(best):
            break
        best = trial
    return best


def render(m: dict, theme, meta: dict) -> str:
    wide = bool(meta.get("wide"))
    motif = m.get("motif") if m.get("motif") in motifs.DRAW else "plain"
    ground, ink, spot = motifs.COLOURS[motif]
    w, h = (WIDE, WIDE_HEIGHT) if wide else (W, HEIGHT)
    size, col, body = (68, 380, 20) if wide else (42, W - 2 * M, 16)
    lines = _balanced(m.get("tagline") or "", body, col, 3 if wide else 2)
    lead = body * 1.4
    base = h - M - 4 - (len(lines) - 1) * lead if lines else h - M
    name, size = lettering.fit(m["title"], size, col)
    out = [lettering.draw(name, M, base - (body * 1.95 if lines else 0), size, ink)]
    out += [text(M, base + i * lead, ln, body, ink) for i, ln in enumerate(lines)]
    art = motifs.DRAW[motif](ink, spot, ground)
    art = f'<g transform="translate(436 44)">{art}</g>' if wide else art
    uid = f"po-{meta['name']}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{num(h)}" viewBox="0 0 {w} {num(h)}" role="img" '
            f'aria-labelledby="{uid}-t {uid}-d"><title id="{uid}-t">{esc(meta["title"], 120)}</title>'
            f'<desc id="{uid}-d">{esc(meta["alt"], 600)}</desc>{css(motifs.RULES[motif])}'
            f'<rect width="{w}" height="{num(h)}" rx="8" fill="{ground}"/>{art}{"".join(out)}</svg>\n')
