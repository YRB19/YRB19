"""Generate the handwritten name (curated, no data in it).
Run: python3 scripts/generate_identity.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Outlines, because GitHub strips web fonts from README images. One path per letter, baseline at y=0.
HAND = json.loads(Path(__file__).with_name('name_handwriting.json').read_text(encoding='utf-8'))
SIZE, PAD = 64, 4
INK = {'light': '#1F2328', 'dark': '#F0F6FC'}


def render(mode):
    k = SIZE / HAND['upm']
    left, top, right, bottom = HAND['bounds']
    width, height = round((right - left) * k + PAD), round((bottom - top) * k + 2 * PAD)
    letters = "\n".join(f'<path d="{d}"/>' for d in HAND['letters'])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="title desc">
<title id="title">Rishit Babbar</title>
<desc id="desc">The name Rishit Babbar, handwritten.</desc>
<g transform="translate({-left * k:.2f} {PAD - top * k:.2f}) scale({k:.4f})" fill="{INK[mode]}">
{letters}
</g>
</svg>
'''


if __name__ == '__main__':
    dest = ROOT / 'assets' / 'identity'
    dest.mkdir(parents=True, exist_ok=True)
    for mode in ('light', 'dark'):
        (dest / f'name.{mode}.svg').write_text(render(mode))
