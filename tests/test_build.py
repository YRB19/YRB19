import datetime as dt
import json

import pytest

from profileos.build import BuildError, build
from profileos.github.client import GitHubError
from profileos.github.fixtures import FixtureClient

from conftest import NOW


class Failing:
    remaining = None

    def graphql(self, *a, **k):
        raise GitHubError("boom")


class Patched(FixtureClient):
    """Fixture client with a hook to tamper with nodes."""

    def __init__(self, now, tamper):
        super().__init__(now)
        self.tamper = tamper

    def _nodes(self):
        nodes = super()._nodes()
        self.tamper(nodes)
        return nodes


def assert_readme_inert(markdown: str):
    """Render the README as CommonMark (raw HTML on, as GitHub does) and check what *elements* come out:
    only our own relative SVG images and https GitHub/known links. Hostile text must not become an element."""
    from html.parser import HTMLParser

    from markdown_it import MarkdownIt

    html_out = MarkdownIt("commonmark", {"html": True}).render(markdown)
    bad, srcs = [], []

    class P(HTMLParser):
        def handle_starttag(self, tag, attrs):
            a = dict(attrs)
            if tag in ("script", "iframe", "object", "embed", "style", "form", "link", "meta"):
                bad.append(f"<{tag}>")
            for key in ("src", "srcset", "href"):
                if key in a:
                    srcs.append((tag, key, a[key]))

    P().feed(html_out)
    assert not bad, bad
    for tag, key, val in srcs:
        assert not val.lower().startswith(("javascript:", "data:", "vbscript:")), (tag, key, val)
        if tag in ("img", "source"):
            assert (val.startswith("assets/generated/") and val.endswith(".svg")) or val in {"assets/identity/name.light.svg", "assets/identity/name.dark.svg"}, (tag, key, val)  # no external images


def cache_files(root):
    return sorted(p.name for p in (root / "data" / "cache").glob("*.json"))


def test_build_twice_is_idempotent(repo_copy):
    r1 = build(repo_copy, fixtures=True, now=NOW)
    assert r1.changed
    snap = {p.name: p.read_text() for p in (repo_copy / "data" / "cache").glob("*.json")}
    readme = (repo_copy / "README.md").read_text()
    r2 = build(repo_copy, client=FixtureClient(NOW), now=NOW + dt.timedelta(hours=6))  # later run, same upstream data
    assert not r2.changed
    assert (repo_copy / "README.md").read_text() == readme
    assert {p.name: p.read_text() for p in (repo_copy / "data" / "cache").glob("*.json")} == snap


def test_manual_text_outside_markers_untouched(repo_copy):
    before = (repo_copy / "README.md").read_text()
    build(repo_copy, fixtures=True, now=NOW)
    after = (repo_copy / "README.md").read_text()
    assert "## Featured Systems" in after and "Engineering Approach" in after
    strip = lambda t: "".join(l for l in t.splitlines(True) if "PROFILEOS" not in l)  # noqa: E731
    for line in ("I build research agents, video pipelines, developer tools, and self-hosted systems.", "I work across interfaces, APIs, storage, and background jobs."):
        assert line in before and line in after


def test_dry_run_writes_nothing(repo_copy):
    before = (repo_copy / "README.md").read_text()
    res = build(repo_copy, fixtures=True, dry_run=True, now=NOW)
    assert res.blocks["BUILDING"]
    assert (repo_copy / "README.md").read_text() == before and cache_files(repo_copy) == []


def test_api_failure_falls_back_to_last_cache(repo_copy):
    build(repo_copy, fixtures=True, now=NOW)
    good = (repo_copy / "README.md").read_text()
    res = build(repo_copy, client=Failing(), now=NOW + dt.timedelta(hours=6))
    assert any("failed" in w for w in res.warnings)
    assert (repo_copy / "README.md").read_text() == good  # still renders, no crash, nothing lost
    res = build(repo_copy, client=Failing(), now=NOW + dt.timedelta(days=3))
    assert "as of 2026-09-30" in (repo_copy / "README.md").read_text()  # stale > 24 h is labelled


def test_no_cache_and_no_api_hides_sections_never_fabricates(repo_copy):
    res = build(repo_copy, client=Failing(), now=NOW)
    for sid in ("SIGNAL", "SELECTED_SYSTEMS", "PROJECT_MAP", "CITY"):
        assert res.blocks[sid] == "", sid                # every fetched-data visual is hidden: no zeros, no placeholders
    assert "github.com" not in res.blocks["BUILDING"]  # only curated Exploring/Learning text remains: no fetched facts or links
    text = (repo_copy / "README.md").read_text()
    assert "github.com/YRB19/UsageOS" not in text and "last push" not in text and "data snapshot" in text


def test_private_repos_never_leak(repo_copy):
    def add_private(nodes):
        leak = json.loads(json.dumps(nodes[0]))
        leak.update(name="SecretRepo", nameWithOwner="YRB19/SecretRepo", isPrivate=True)
        nodes.append(leak)

    build(repo_copy, client=Patched(NOW, add_private), now=NOW)
    blob = (repo_copy / "README.md").read_text() + "".join(p.read_text() for p in (repo_copy / "data" / "cache").glob("*.json"))
    assert "SecretRepo" not in blob


def test_repo_text_is_sanitised(repo_copy):
    import yaml

    p = repo_copy / "data" / "projects.yml"
    d = yaml.safe_load(p.read_text())
    d["UsageOS"]["verified"] = False  # unverified cards render GitHub's own description, so make it hostile
    p.write_text(yaml.safe_dump(d, sort_keys=False))
    evil = "Nice\x00tool <script>alert(1)</script> ![x](https://evil/x.png) [click](javascript:alert(1))\n\n# heading"

    def tamper(nodes):
        nodes[0]["description"] = evil

    res = build(repo_copy, client=Patched(NOW, tamper), now=NOW)
    text = (repo_copy / "README.md").read_text()
    assert "<script>" not in text and "\x00" not in text
    assert_readme_inert(text)  # hostile text may appear only as inert, escaped attribute text
    card = res.asset_objects["card-usageos"].svg["light"]
    assert "<script" not in card and "&lt;script&gt;" in card  # rendered as inert text, escaped


def test_invalid_data_blocks_build_and_writes_nothing(repo_copy):
    (repo_copy / "data" / "projects.yml").write_text("UsageOS: {repo: bad, category: nope, status: active}\n")
    before = (repo_copy / "README.md").read_text()
    with pytest.raises(BuildError):
        build(repo_copy, fixtures=True, now=NOW)
    assert (repo_copy / "README.md").read_text() == before and cache_files(repo_copy) == []


def test_broken_marker_fails_without_writing(repo_copy):
    p = repo_copy / "README.md"
    p.write_text(p.read_text().replace("<!-- PROFILEOS:START:SIGNAL -->", ""))
    with pytest.raises(BuildError):
        build(repo_copy, fixtures=True, now=NOW)


def _ctx(repo_copy, client=None, now=NOW):
    """A fully-built Context (fixtures) for asserting on the shared view-models."""
    from profileos.data import load_all
    from profileos.generators.sections import Context

    data = load_all(repo_copy / "data")
    c = client or FixtureClient(now)
    from profileos.github.fetch import fetch_repos, fetch_contributions

    ds = {**fetch_repos(c, "YRB19", now), "contributions": fetch_contributions(c, "YRB19", now)}
    return Context(data, ds, {k: 0.0 for k in ds}, now, now.date().isoformat(), {})


def test_verified_cards_use_evidence_backed_text(repo_copy):
    from profileos.generators import models

    cards = {c["slug"]: c for c in models.card_models(_ctx(repo_copy))}
    assert cards["UsageOS"]["tagline"] == "Self-hosted multi-account Claude.ai usage tracking platform"
    assert cards["UsageOS"]["stack"][:2] == ["FastAPI", "PostgreSQL"]


def test_unverified_projects_fall_back_to_github_facts_only(repo_copy):
    import yaml
    from profileos.generators import models

    p = repo_copy / "data" / "projects.yml"
    d = yaml.safe_load(p.read_text())
    d["UsageOS"]["verified"] = False
    p.write_text(yaml.safe_dump(d, sort_keys=False))
    cards = {c["slug"]: c for c in models.card_models(_ctx(repo_copy))}
    assert cards["UsageOS"]["tagline"] == "Synthetic fixture description for UsageOS"  # GitHub's own description
    assert cards["UsageOS"]["stack"] == ["Python"]                                      # primary language only


def test_only_evidence_backed_status_is_displayed(repo_copy):
    from profileos.generators import models

    cards = {c["slug"]: c["status"] for c in models.card_models(_ctx(repo_copy))}
    assert cards == {"UsageOS": None, "ResearchOS": None, "ClipOS": None, "CompanionOS": "active"}


def test_manual_override_wins(repo_copy):
    (repo_copy / "data" / "overrides.yml").write_text("focus: {ClipOS: force_active, UsageOS: hide}\n")
    res = build(repo_copy, fixtures=True, dry_run=True, now=NOW)
    recent = [l for l in res.blocks["BUILDING"].splitlines() if l.startswith("**Recent activity**")][0]
    assert "UsageOS" not in recent
    assert "[ClipOS](https://github.com/YRB19/ClipOS)" in recent


def test_publish_false_beats_force_active(repo_copy):
    (repo_copy / "data" / "overrides.yml").write_text("focus: {NetOS: force_active, FREYA: force_active}\n")
    res = build(repo_copy, fixtures=True, dry_run=True, now=NOW)
    for text in list(res.blocks.values()) + [a.alt for a in res.asset_objects.values()]:
        assert "NetOS" not in text and "FREYA" not in text


def test_profile_repo_is_excluded_from_activity(repo_copy):
    def add_self(nodes):
        me = json.loads(json.dumps(nodes[0]))
        me.update(name="YRB19", nameWithOwner="YRB19/YRB19")
        nodes.append(me)

    res = build(repo_copy, client=Patched(NOW, add_self), dry_run=True, now=NOW)
    assert "github.com/YRB19/YRB19)" not in res.blocks["BUILDING"] + res.blocks["CITY"]


def test_display_limit_respected(repo_copy):
    (repo_copy / "data" / "profile.yml").write_text((repo_copy / "data" / "profile.yml").read_text().replace("max_currently_building: 5", "max_currently_building: 2"))
    res = build(repo_copy, fixtures=True, dry_run=True, now=NOW)
    recent = [l for l in res.blocks["BUILDING"].splitlines() if l.startswith("**Recent activity**")][0]
    assert recent.count("](") == 2
