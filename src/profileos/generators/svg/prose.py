"""Readable narrative cards with a repeating accent; content comes from curated data."""
from .base import PAD, W, css, document, g, text, wrap_text

ANIM = css('@keyframes prose-light{0%,100%{opacity:.35}50%{opacity:1}}'
           '.prose-light{animation:prose-light 8s ease-in-out infinite}'
           '@keyframes prose-copy{0%,100%{opacity:.88}50%{opacity:1}}'
           '.prose-copy{animation:prose-copy 12s ease-in-out infinite}')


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
    accent = f'<path class="prose-light" d="M20 12H60" stroke="{theme.accent}" stroke-width="2"/>'
    return document(meta, theme, y - 12, accent + g('prose-copy', ''.join(body)), defs=ANIM)
