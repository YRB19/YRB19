"""The name banner is deterministic, self-contained, and readable without motion."""
import runpy
import xml.etree.ElementTree as ET
from pathlib import Path

from profileos.generators.svg.tokens import contrast

ROOT = Path(__file__).resolve().parents[1]
mod = runpy.run_path(str(ROOT / 'scripts/generate_identity.py'))
NS = {'s': 'http://www.w3.org/2000/svg'}


def test_identity_assets_match_generator_and_have_motion_fallback():
    for mode, page in (('light', '#FFFFFF'), ('dark', '#0D1117')):
        svg = mod['render'](mode)
        assert svg == (ROOT / 'assets' / 'identity' / f'name.{mode}.svg').read_text()
        tree = ET.fromstring(svg)
        assert tree.find('s:title', NS).text == 'Rishit Babbar'
        style = tree.find('s:style', NS).text
        assert 'infinite' not in style                     # one hop on load, then still
        assert '@media (prefers-reduced-motion: reduce)' in style and 'animation:none' in style
        assert tree.findall('.//s:text', NS) == []         # outlines only: no font fallback
        assert len(tree.findall('.//s:path', NS)) == 12 + 2   # twelve letters, two loose dots
        assert all(n.tag.split('}')[-1] not in {'script', 'foreignObject', 'image'} for n in tree.iter())
        assert not any('href' in attr for n in tree.iter() for attr in n.attrib)
        assert all(contrast(c, page) >= 3 for c in (mod['INK'][mode], *mod['DOTS'][mode]))
