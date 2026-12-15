"""Activity bars: commits per project over the window, in curated (not performance) order."""
from .base import PAD, W, css, document, fit_text, g, line, rect, text, text_width, footer

TITLE = "Commits by project"
ROW = 34


def title(m: dict) -> str:
    return m.get("title", TITLE)


def alt(m: dict) -> str:
    rows = ", ".join(f"{r['label']} {r['value']:,}" for r in m["rows"])
    return f"{title(m)}, {m['window'].lower()}: {rows}. {m['note']}"


def render(m: dict, theme, meta: dict) -> str:
    rows = m["rows"]
    top = max(r["value"] for r in rows)
    val_w = max(text_width(f"{r['value']:,}", 16, bold=True) for r in rows)
    label_cap = min(128, (W - 2 * PAD) - val_w - 10 - 14 - 90)  # always leave >= 90 units for the bar
    label_w = min(label_cap, max(text_width(r["label"], 16) for r in rows))
    bar_x = PAD + label_w + 14
    bar_end = W - PAD - val_w - 10
    track = bar_end - bar_x
    body = [
        text(PAD, 34, title(m), 18, theme.text, bold=True),
        text(W - PAD, 34, m["window"], 16, theme.muted, anchor="end"),
        line(PAD, 48, W - PAD, 48, theme.border),
    ]
    for i, r in enumerate(rows):
        cy = 72 + i * ROW
        body.append(text(PAD, cy + 5.5, fit_text(r["label"], 16, label_w), 16, theme.text))
        body.append(rect(bar_x, cy - 5, track, 10, fill=theme.mix(theme.surface, theme.border, 0.7), rx=5))
        if r["value"] > 0:
            body.append(g(f"bar-lit{i}", rect(bar_x, cy - 5, max(4.0, track * r["value"] / top), 10, fill=theme.accent, rx=5)))
        body.append(text(W - PAD, cy + 5.5, f"{r['value']:,}", 16, theme.text, bold=True, anchor="end"))
    foot_y = 72 + (len(rows) - 1) * ROW + 34
    note_svg, height = footer(m["note"], foot_y, theme)
    body.append(note_svg)
    anim = css("@keyframes bar-light{0%,100%{opacity:.4}30%,50%{opacity:1}}" +
               "".join(f".bar-lit{i}{{animation:bar-light 4.5s ease-in-out {i * .35:.2f}s infinite}}" for i in range(len(rows))))
    return document(meta, theme, height, "".join(body), defs=anim)
