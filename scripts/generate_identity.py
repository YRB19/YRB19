"""Generate the name banner (curated, no data in it).
Run: python3 scripts/generate_identity.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from profileos.generators.svg import lettering  # noqa: E402

NAME, WIDTH, PAD = 'Rishit Babbar', 880, 6
INK = {'light': '#1F2328', 'dark': '#F0F6FC'}
# The dots of the two i's take plate colours, nudged per mode so they stay visible on GitHub's background.
DOTS = {'light': ('#B80F2E', '#1F3FB0'), 'dark': ('#F4C430', '#FF6B81')}


def render(mode):
    size = (WIDTH - 2 * PAD) / lettering.width(NAME, 1)
    k, base = size / 1000, round(size * .80) + 10
    out, x, dot = [], PAD / k, 0
    for char in NAME:
        advance, d = lettering.GLYPHS[char]
        contours = ['M' + c for c in d.split('M')[1:]]
        if char == 'i':
            contours.sort(key=_top)
            out.append(f'<g transform="translate({x:.0f} 0)"><path class="dot{dot}" fill="{DOTS[mode][dot]}" d="{contours.pop(0)}"/></g>')
            dot += 1
        if contours:
            out.append(f'<path transform="translate({x:.0f} 0)" d="{"".join(contours)}"/>')
        x += advance
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {base + 8}" role="img" aria-labelledby="title desc">
<title id="title">Rishit Babbar</title>
<desc id="desc">The name Rishit Babbar in heavy poster lettering. The dots of the two i's hop once and land.</desc>
<style>
.dot0 {{ animation:hop .7s ease-out .5s 1; }}
.dot1 {{ animation:hop .7s ease-out .68s 1; }}
@keyframes hop {{ 0%,100% {{ transform:translateY(0); }} 40% {{ transform:translateY(-70px); }} 75% {{ transform:translateY(14px); }} }}
@media (prefers-reduced-motion: reduce) {{ .dot0,.dot1 {{ animation:none; }} }}
</style>
<g transform="translate(0 {base}) scale({k:.4f})" fill="{INK[mode]}">
{chr(10).join(out)}
</g>
</svg>
'''


def _top(contour):
    """y of the contour's first point: enough to tell the dot from the stem."""
    return int(re.findall(r'-?\d+', contour)[1])


if __name__ == '__main__':
    dest = ROOT / 'assets' / 'identity'
    dest.mkdir(parents=True, exist_ok=True)
    for mode in ('light', 'dark'):
        (dest / f'name.{mode}.svg').write_text(render(mode))
