"""Search-engine metadata: every page the sitemap lists must stand on its own.

Each indexable page gets its own title, description and canonical URL, exactly one
`<h1>`, share tags that point at itself, and JSON-LD that parses. These checks walk the
sitemap rather than a hand-kept list, so a topic added later is covered automatically.
"""

from __future__ import annotations

import json
import re
from html.parser import HTMLParser
from typing import Any

from app.content.copy_registry import REGISTRY
from app.content.topics import TOGGLEABLE_TOPICS
from app.repositories.topic_visibility_repository import TopicVisibilityRepository

CANONICAL = "https://velaclasica.ar"


class _HeadParser(HTMLParser):
    """Collects the tags and text the checks below look at."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.meta: dict[str, list[str]] = {}
        self.canonicals: list[str] = []
        self.h1_count = 0
        self.json_ld: list[str] = []
        self._in_title = False
        self._in_json_ld = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: v or "" for k, v in attrs}
        if tag == "title":
            self._in_title = True
        elif tag == "meta":
            name = a.get("name") or a.get("property")
            if name:
                self.meta.setdefault(name, []).append(a.get("content", ""))
        elif tag == "link" and a.get("rel") == "canonical":
            self.canonicals.append(a.get("href", ""))
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "script" and a.get("type") == "application/ld+json":
            self._in_json_ld = True
            self.json_ld.append("")

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        elif tag == "script":
            self._in_json_ld = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
        elif self._in_json_ld:
            self.json_ld[-1] += data


def _parse(html: str) -> _HeadParser:
    parser = _HeadParser()
    parser.feed(html)
    return parser


def _publish_all_and_canonicalize(app_instance: Any, monkeypatch: Any) -> None:
    monkeypatch.setitem(app_instance.config, "CANONICAL_URL", CANONICAL)
    with app_instance.app_context():
        for topic in TOGGLEABLE_TOPICS:
            TopicVisibilityRepository.set_enabled(topic.slug, True)


def _sitemap_locs(client: Any) -> list[str]:
    body = client.get("/sitemap.xml").get_data(as_text=True)
    return re.findall(r"<loc>([^<]+)</loc>", body)


def _types(json_ld: list[str]) -> set[str]:
    found: set[str] = set()
    for block in json_ld:
        data = json.loads(block)
        for node in data.get("@graph", [data]):
            found.add(node["@type"])
    return found


def test_every_sitemap_page_has_its_own_metadata(
    client: Any, app_instance: Any, monkeypatch: Any
) -> None:
    _publish_all_and_canonicalize(app_instance, monkeypatch)
    locs = _sitemap_locs(client)
    assert len(locs) == 1 + len(TOGGLEABLE_TOPICS)

    titles: set[str] = set()
    descriptions: set[str] = set()
    for loc in locs:
        resp = client.get(loc.removeprefix(CANONICAL), base_url=CANONICAL)
        assert resp.status_code == 200, loc
        page = _parse(resp.get_data(as_text=True))

        assert 30 <= len(page.title) <= 65, (loc, page.title)
        (description,) = page.meta["description"]
        assert 110 <= len(description) <= 160, (loc, description)
        titles.add(page.title)
        descriptions.add(description)

        assert page.canonicals == [loc]
        assert page.meta["og:url"] == [loc]
        assert page.meta["twitter:card"] == ["summary_large_image"]
        for tag in ("og:title", "og:description", "og:image", "og:type"):
            assert page.meta.get(tag, [""])[0], (loc, tag)
        assert page.meta["og:image"][0].startswith(CANONICAL + "/static/")
        assert page.h1_count == 1, loc

        types = _types(page.json_ld)
        if loc == CANONICAL + "/":
            assert {"WebSite", "WebPage"} <= types
        else:
            assert "BreadcrumbList" in types, loc

    assert len(titles) == len(locs), "titles must be unique"
    assert len(descriptions) == len(locs), "descriptions must be unique"


def test_topic_breadcrumb_points_home_then_to_the_page(
    client: Any, app_instance: Any, monkeypatch: Any
) -> None:
    _publish_all_and_canonicalize(app_instance, monkeypatch)
    page = _parse(client.get("/routes", base_url=CANONICAL).get_data(as_text=True))
    (block,) = page.json_ld
    graph = json.loads(block)["@graph"]
    crumbs = next(n for n in graph if n["@type"] == "BreadcrumbList")["itemListElement"]
    assert [c["item"] for c in crumbs] == [CANONICAL + "/", CANONICAL + "/routes"]
    assert [c["position"] for c in crumbs] == [1, 2]
    webpage = next(n for n in graph if n["@type"] == "CollectionPage")
    assert webpage["url"] == CANONICAL + "/routes"


def test_canonical_ignores_query_string(
    client: Any, app_instance: Any, monkeypatch: Any
) -> None:
    _publish_all_and_canonicalize(app_instance, monkeypatch)
    page = _parse(client.get("/crew-program?sent=1", base_url=CANONICAL).get_data(as_text=True))
    assert page.canonicals == [CANONICAL + "/crew-program"]


def test_not_found_page_declares_no_canonical(
    client: Any, app_instance: Any, monkeypatch: Any
) -> None:
    _publish_all_and_canonicalize(app_instance, monkeypatch)
    resp = client.get("/no-such-page", base_url=CANONICAL)
    assert resp.status_code == 404
    assert _parse(resp.get_data(as_text=True)).canonicals == []


def test_default_seo_copy_fits_search_results() -> None:
    """The shipped defaults stay within what Google shows without truncating."""
    defaults = REGISTRY.defaults
    titles = ["seo.title"] + [f"seo.page.{t.slug}.title" for t in TOGGLEABLE_TOPICS]
    for key in titles:
        assert 30 <= len(defaults[key]) <= 60, (key, defaults[key])
    for topic in TOGGLEABLE_TOPICS:
        key = f"seo.page.{topic.slug}.description"
        assert 110 <= len(defaults[key]) <= 155, (key, defaults[key])
