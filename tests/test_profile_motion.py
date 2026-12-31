"""Every generated visual carries safe repeating motion and a static fallback."""
from profileos.build import build
from profileos.github.fixtures import FixtureClient
from profileos.generators.svg import safety
from conftest import NOW


def test_every_generated_widget_animates_with_reduced_motion(repo_copy):
    result = build(repo_copy, client=FixtureClient(NOW), now=NOW, dry_run=True)
    for name, asset in result.asset_objects.items():
        for mode, svg in asset.svg.items():
            assert '@keyframes' in svg and 'infinite' in svg, (name, mode)
            assert 'prefers-reduced-motion: reduce' in svg, (name, mode)
            assert safety.validate(svg, safety.LIMITS['wide']) == [], (name, mode)
    assert {'plate-usageos', 'plate-clipos'} <= result.asset_objects.keys()


def test_chart_loops_do_not_change_measured_geometry():
    from profileos.generators.svg import bars, city, rhythm
    assert 'scale' not in city.ANIM and 'translate' not in city.ANIM
    assert 'scale' not in rhythm.ANIM and 'translate' not in rhythm.ANIM


def test_noticeable_motion_is_limited_to_accents():
    from profileos.generators.svg import cards, motifs
    assert '4.5s linear infinite' in cards.ANIM and 'stroke-dashoffset:-320' in cards.ANIM
    for style in (cards.ANIM, *motifs.RULES.values()):
        assert 'opacity' not in style  # nothing flashes or fades
    for name, rules in motifs.RULES.items():
        assert rules.count('@keyframes') == 1, name  # one movement per plate
