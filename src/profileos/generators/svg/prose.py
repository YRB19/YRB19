"""Readable narrative cards with a repeating accent; content comes from curated data."""
from .base import PAD, W, css, document, g, text, wrap_text

ANIM = css('@keyframes prose-light{from{stroke-dashoffset:72}to{stroke-dashoffset:-320}}'
           '.prose-light{animation:prose-light 4.5s linear infinite}')


def title(m):
    return m['title']


def alt(m):
    return '. '.join(f"{label}: {value}" for label, value in m['rows'])


def render(m, theme, meta):
    y, body = 34, []
    for label, value in m['rows']:
        body.append(text(PAD, y, label, 16, theme.accent_text, bold=True))
        for ln in wrap_text(value, 16, W - PAD * 2, 6):
            y += 23
            body.append(text(PAD, y, ln, 16, theme.text))
        y += 36
    accent = f'<path class="prose-light" d="M20 12H412" stroke="{theme.accent}" stroke-width="2.5" stroke-linecap="round" stroke-dasharray="72 320"/>'
    return document(meta, theme, y - 12, accent + ''.join(body), defs=ANIM)
