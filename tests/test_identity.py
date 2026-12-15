"""The animated identity is deterministic, self-contained, and readable without motion."""
import runpy
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
render = runpy.run_path(str(ROOT / 'scripts/generate_identity.py'))['render']
NS = {'s': 'http://www.w3.org/2000/svg'}


def test_identity_assets_match_generator_and_have_motion_fallback():
    for mode in ('light', 'dark'):
        svg = render(mode)
        assert svg == (ROOT / 'assets' / 'identity' / f'name.{mode}.svg').read_text()
        tree = ET.fromstring(svg)
        assert tree.find('s:title', NS).text == 'Rishit Babbar — Systems Builder'
        style = tree.find('s:style', NS).text
        assert '@keyframes assemble' in style
        assert 'opacity:.8' in style
        assert tree.findall('s:text', NS) == []  # no tiny labels or dashboard chrome
        assert '@media (prefers-reduced-motion: reduce)' in style
        assert 'animation:none' in style
        assert all(n.tag.split('}')[-1] not in {'script', 'foreignObject', 'image'} for n in tree.iter())
        assert not any('href' in attr for n in tree.iter() for attr in n.attrib)
        assert len(tree.findall('.//s:rect[@class="pixel"]', NS)) > 150
