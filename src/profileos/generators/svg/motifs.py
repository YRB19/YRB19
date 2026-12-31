"""One drawing per project, showing what the software does. Each draws inside a 432 x 180 box and is illustrative:
no motif plots measured data. A motif has a single slow movement, and stands on its own without it."""
from .base import line, num, rect

# name -> (ground, ink, spot)
COLOURS = {
    "meters": ("#0F4C3A", "#F1F6EA", "#FF9466"),
    "clips": ("#F4C430", "#1D1A12", "#FFFFFF"),
    "circuit": ("#B80F2E", "#FFFFFF", "#FFD23F"),
    "replay": ("#1F3FB0", "#FFFFFF", "#9FE8FF"),
    "assistant": ("#E6DAF6", "#2C1650", "#7A3FF2"),
    "evidence": ("#0A5F69", "#F2FBFA", "#FFC857"),
    "plain": ("#30363D", "#FFFFFF", "#C9D1D9"),
}
RULES = {
    "meters": "@keyframes m-reset{0%,55%{transform:scaleX(1)}62%,68%{transform:scaleX(0)}100%{transform:scaleX(1)}}"
              ".m-reset{animation:m-reset 9s ease-in-out infinite;transform-box:fill-box;transform-origin:left center}",
    "clips": "@keyframes m-play{from{transform:translateX(0)}to{transform:translateX(384px)}}"
             ".m-play{animation:m-play 12s linear infinite}",
    "circuit": "@keyframes m-lap{from{stroke-dashoffset:1000}to{stroke-dashoffset:0}}"
               + "".join(f".m-car{i}{{animation:m-lap {d}s linear {s}s infinite}}" for i, (d, s) in enumerate(((9, 0), (9.4, -.9), (9.9, -2.1)))),
    "replay": "@keyframes m-replay{from{transform:translateX(0)}to{transform:translateX(384px)}}"
              ".m-replay{animation:m-replay 14s linear infinite}",
    "assistant": "@keyframes m-link{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}"
             ".m-link{animation:m-link 4s linear infinite}",
    "evidence": "@keyframes m-flow{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}"
                ".m-flow{animation:m-flow 4s linear infinite}",
    "plain": "@keyframes m-turn{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}"
             ".m-turn{animation:m-turn 9s linear infinite}",
}


def _alpha(shape: str, a: float) -> str:
    return f'<g opacity="{num(a)}">{shape}</g>'


def _path(d: str, stroke: str, sw: float, extra: str = "") -> str:
    return f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{num(sw)}" stroke-linejoin="round" {extra}/>'


def meters(ink, spot, ground):
    """Accounts side by side; the one at its limit resets."""
    out = []
    for i, share in enumerate((1, .74, .88, .42, .17)):
        y = 26 + i * 31
        out.append(_alpha(rect(24, y, 384, 19, fill=ink), .16))
        bar = rect(24, y, 384 * share, 19, fill=spot if i == 0 else ink)
        out.append(f'<g class="m-reset">{bar}</g>' if i == 0 else bar)
        out += [rect(24 + 384 * k / 7 - 1.5, y, 3, 19, fill=ground) for k in range(1, 7)]
    return "".join(out)


def clips(ink, spot, ground):
    """One long recording; three moments become vertical clips with captions."""
    levels = (5, 9, 14, 8, 6, 12, 20, 25, 17, 22, 10, 6, 8, 5, 11, 7, 13, 9, 19, 26, 23, 15, 21, 9, 7, 5, 12, 8, 10, 6, 15, 24, 18, 26, 20, 11, 6, 9, 7, 5, 8, 4)
    picks = ((6, 10), (18, 22), (30, 34))
    out = []
    for i, h in enumerate(levels):
        on = any(a <= i <= b for a, b in picks)
        bar = rect(24 + i * 9.2, 46 - h, 5.6, 2 * h, fill=ink)
        out.append(bar if on else _alpha(bar, .3))
    for (a, b), cx in zip(picks, (99, 212, 323)):
        l, r = 24 + a * 9.2, 24 + b * 9.2 + 5.6
        out.append(_alpha(f'<path d="M{num(l)} 76H{num(r)}L{cx + 24} 90H{cx - 24}Z" fill="{ink}"/>', .18))
        out.append(rect(cx - 24, 90, 48, 84, fill=ink, rx=4))
        out.append(f'<circle cx="{cx}" cy="116" r="10" fill="{ground}"/>')
        out.append(rect(cx - 16, 146, 32, 5, fill=spot) + rect(cx - 11, 155, 22, 5, fill=spot))
    out.append(f'<g class="m-play">{rect(22, 12, 3, 68, fill=ink)}</g>')
    return "".join(out)


TRACK = ("M150 150H330C372 150 398 132 398 104C398 78 374 70 350 74C322 79 312 66 322 48C332 28 312 18 288 22L214 36C192 40 188 58 "
         "204 68C224 82 214 100 190 98L150 94C120 92 108 104 108 122C108 140 124 150 150 150Z")


def circuit(ink, spot, ground):
    """Cars on a circuit, next to their timing tower. The circuit is invented."""
    out = [_alpha(_path(TRACK, ink, 20), .22), _path(TRACK, ink, 2.5), rect(238, 139, 4, 22, fill=ink)]
    for i, colour in enumerate((spot, ink, "#1A0208")):
        out.append(_path(TRACK, colour, 11, f'class="m-car{i}" pathLength="1000" stroke-dasharray="22 978" stroke-dashoffset="{1000 - i * 60}"'))
    for i in range(5):
        y = 26 + i * 27
        out.append(rect(24, y, 6, 17, fill=(spot, ink, "#1A0208", ink, ink)[i]))
        out.append(_alpha(rect(34, y, 44 - i * 5, 17, fill=ink), .55))
    return "".join(out)


def replay(ink, spot, ground):
    """A recorded series replayed twice: before costs, and after them."""
    gross = (96, 88, 92, 74, 80, 62, 70, 58, 66, 48, 56, 60, 44, 52, 40, 50, 42)
    net = [v + 5 + i * 4.6 for i, v in enumerate(gross)]
    pts = lambda vs: [(24 + i * 24, v + 14) for i, v in enumerate(vs)]

    def steps(ps):
        d = f"M{num(ps[0][0])} {num(ps[0][1])}"
        return d + "".join(f"H{num(x)}V{num(y)}" for x, y in ps[1:])

    a, b = pts(gross), pts(net)
    back = f"V{num(b[-1][1])}" + "".join(f"V{num(y)}H{num(x)}" for x, y in b[-2::-1])
    out = [_alpha(line(24 + i * 48, 24, 24 + i * 48, 172, ink), .2) for i in range(9)]
    out.append(_alpha(f'<path d="{steps(a)}{back}V{num(a[0][1])}Z" fill="{spot}"/>', .3))
    out += [_path(steps(a), ink, 4), _path(steps(b), spot, 4)]
    out.append(f'<g class="m-replay">{rect(23, 24, 2.5, 148, fill=ink)}</g>')
    return "".join(out)


def _page(x, y, w, h, fill, rule, rows):
    fold = w * .26
    sheet = f'<path d="M{num(x)} {num(y)}h{num(w - fold)}l{num(fold)} {num(fold)}v{num(h - fold)}h{num(-w)}Z" fill="{fill}"/>'
    return sheet + "".join(rect(x + w * .18, y + h * (.36 + .17 * i), w * (.64 if i % 2 == 0 else .44), max(2, h * .06), fill=rule) for i in range(rows))


def _streams(ends, target, ink, spot, cls):
    out = []
    for i, (x, y) in enumerate(ends):
        mid = (x + target[0]) / 2
        d = f"M{x} {y}C{num(mid)} {y} {num(mid)} {target[1]} {target[0]} {target[1]}"
        out.append(_alpha(_path(d, ink, 2.5), .35))
        out.append(_path(d, spot, 4, f'class="{cls}" pathLength="100" stroke-dasharray="14 86" stroke-dashoffset="{(i * 23) % 100}"'))
    return "".join(out)


def assistant(ink, spot, ground):
    """A voice in the middle, working across documents, tasks, calendar, messages, time and the terminal."""
    spots = ((62, 40), (112, 98), (62, 156), (370, 40), (320, 98), (370, 156))
    glyphs = (
        rect(-9, -8, 18, 3, fill=ground) + rect(-9, -1.5, 18, 3, fill=ground) + rect(-9, 5, 11, 3, fill=ground),
        _path("M-8 0L-2.500 6L8.500 -6", ground, 3.5),
        rect(-10, -9, 20, 5, fill=ground) + "".join(rect(x, y, 5, 4, fill=ground) for y in (-1, 5) for x in (-10, -2.5, 5)),
        f'<path d="M-10 -9H10V5H-1L-7 11V5H-10Z" fill="{ground}"/>',
        _path("M0 -9a9 9 0 1 1 0 18a9 9 0 1 1 0-18ZM0 -4.500V0.500L4 3", ground, 2.8),
        _path("M-9 -7L-2 0L-9 7M1 7H9", ground, 3.2),
    )
    out = [_streams(spots, (216, 98), ink, spot, "m-link")]
    out += [f'<g transform="translate({x} {y})">{rect(-20, -20, 40, 40, fill=ink, rx=9)}{g}</g>' for (x, y), g in zip(spots, glyphs)]
    out.append(f'<circle cx="216" cy="98" r="60" fill="{spot}"/>')
    out += [rect(184.5 + i * 14, 98 - h, 7, 2 * h, fill="#FFFFFF", rx=3.5) for i, h in enumerate((11, 25, 36, 19, 9))]
    return "".join(out)


def evidence(ink, spot, ground):
    """Parallel searches merging into one cited report."""
    ends = tuple((52, 32 + i * 32) for i in range(5))
    out = [_streams(ends, (304, 96), ink, spot, "m-flow")]
    out += [f'<circle cx="{x}" cy="{y}" r="11" fill="{ground}" stroke="{ink}" stroke-width="5"/>' for x, y in ends]
    return "".join(out) + _page(304, 28, 98, 136, ink, ground, 4)


def plain(ink, spot, ground):
    """Fallback for a project without a drawing of its own."""
    d = "M216 26a70 70 0 1 1 0 140a70 70 0 1 1 0-140Z"
    return _alpha(_path(d, ink, 14), .25) + _path(d, spot, 14, 'class="m-turn" pathLength="100" stroke-dasharray="28 72"')


DRAW = {f.__name__: f for f in (meters, clips, circuit, replay, assistant, evidence, plain)}
