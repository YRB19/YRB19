"""Generate the curated contribution-square name banner; no activity data is implied.
Run: python3 scripts/generate_identity.py
"""
from pathlib import Path

GLYPHS = {
    'R': ['11110','10001','10001','11110','10100','10010','10001'],
    'I': ['111','010','010','010','010','010','111'],
    'S': ['01111','10000','10000','01110','00001','00001','11110'],
    'H': ['10001','10001','10001','11111','10001','10001','10001'],
    'T': ['11111','00100','00100','00100','00100','00100','00100'],
    'B': ['11110','10001','10001','11110','10001','10001','11110'],
    'A': ['01110','10001','10001','11111','10001','10001','10001'],
}

def render(mode):
    """A single typographic gesture; readable throughout a quiet repeating wave."""
    dark = mode == 'dark'
    ink = '#78e8b0' if dark else '#147d56'
    cells = set()
    x = 0
    for char in 'RISHIT BABBAR':
        if char == ' ':
            x += 3
            continue
        rows = GLYPHS[char]
        for y, row in enumerate(rows):
            cells.update((x + col, y) for col, value in enumerate(row) if value == '1')
        x += len(rows[0]) + 1
    pitch = 10.5
    left = (880 - ((x - 2) * pitch + 8)) / 2
    out = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 160" role="img" aria-labelledby="title desc">
<title id="title">Rishit Babbar — Systems Builder</title>
<desc id="desc">Rishit Babbar drawn in green squares with a gentle repeating light wave. Decorative lettering, not contribution data.</desc>
<style>
.pixel { animation: assemble 5.5s ease-in-out infinite; animation-delay:var(--delay); transform-box:fill-box; transform-origin:center; }
@keyframes assemble { 0%,30%,100% { opacity:.8; transform:translateY(0); } 42% { opacity:.5; transform:translateY(3px); } 55% { opacity:1; transform:translateY(-4px); } 70% { opacity:.8; transform:translateY(0); } }
@media (prefers-reduced-motion: reduce) { .pixel { animation:none; } }
</style>''']
    for col, row in sorted(cells):
        out.append(f'<rect class="pixel" x="{left + col * pitch:.2f}" y="{45 + row * pitch:.2f}" width="8" height="8" rx="1.5" fill="{ink}" style="--delay:{col * .014:.3f}s"/>')
    return '\n'.join(out + ['</svg>', ''])

if __name__ == '__main__':
    dest = Path(__file__).resolve().parents[1] / 'assets' / 'identity'
    dest.mkdir(parents=True, exist_ok=True)
    for mode in ('light', 'dark'):
        (dest / f'name.{mode}.svg').write_text(render(mode))
