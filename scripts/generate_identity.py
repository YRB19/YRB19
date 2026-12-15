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
    dark = mode == 'dark'
    bg, muted = ('#0d1117', '#161b22') if dark else ('#ffffff', '#ebedf0')
    palette = ['#0e4429', '#006d32', '#26a641', '#39d353'] if dark else ['#9be9a8', '#40c463', '#30a14e', '#216e39']
    cells = set()
    x = 0
    for char in 'RISHIT BABBAR':
        if char == ' ':
            x += 3
            continue
        rows = GLYPHS[char]
        for y, row in enumerate(rows):
            cells.update((x + col, y) for col, v in enumerate(row) if v == '1')
        x += len(rows[0]) + 1
    width = (x + 3) * 12
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 132" role="img" aria-labelledby="title desc">',
           '<title id="title">Rishit Babbar</title>',
           '<desc id="desc">Decorative contribution-style squares spell Rishit Babbar. This is a name graphic, not contribution data.</desc>',
           f'<rect width="{width}" height="132" rx="12" fill="{bg}"/>']
    for col in range(x + 1):
        for row in range(9):
            active = (col - 1, row - 1) in cells
            fill = palette[(col // 5 + row // 3) % len(palette)] if active else muted
            out.append(f'<rect x="{12 + col * 12}" y="{12 + row * 12}" width="9" height="9" rx="2" fill="{fill}"/>')
    return '\n'.join(out + ['</svg>', ''])

if __name__ == '__main__':
    dest = Path(__file__).resolve().parents[1] / 'assets' / 'identity'
    dest.mkdir(parents=True, exist_ok=True)
    for mode in ('light', 'dark'):
        (dest / f'name.{mode}.svg').write_text(render(mode))
