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
from app.factory import db
from app.models import TopicVisibility
from app.repositories.crew_application_repository import CrewApplicationRepository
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
    assert len(locs) == 1 + len([t for t in TOGGLEABLE_TOPICS if not t.pending])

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
        (share_image,) = page.meta["og:image"]
        assert share_image.startswith(CANONICAL + "/static/")
        assert client.get(share_image.removeprefix(CANONICAL)).status_code == 200, loc
        assert "robots" not in page.meta, loc
        assert page.h1_count == 1, loc

        types = _types(page.json_ld)
        if loc == CANONICAL + "/":
            assert {"WebSite", "Organization", "WebPage"} <= types
        else:
            assert "BreadcrumbList" in types, loc

    assert len(titles) == len(locs), "titles must be unique"
    assert len(descriptions) == len(locs), "descriptions must be unique"


def test_topic_breadcrumb_points_home_then_to_the_page(
    client: Any, app_instance: Any, monkeypatch: Any
) -> None:
    _publish_all_and_canonicalize(app_instance, monkeypatch)
    page = _parse(client.get("/rumbos", base_url=CANONICAL).get_data(as_text=True))
    (block,) = page.json_ld
    graph = json.loads(block)["@graph"]
    crumbs = next(n for n in graph if n["@type"] == "BreadcrumbList")["itemListElement"]
    assert [c["item"] for c in crumbs] == [CANONICAL + "/", CANONICAL + "/rumbos"]
    assert [c["position"] for c in crumbs] == [1, 2]
    webpage = next(n for n in graph if n["@type"] == "CollectionPage")
    assert webpage["url"] == CANONICAL + "/rumbos"


def test_canonical_ignores_query_string(
    client: Any, app_instance: Any, monkeypatch: Any
) -> None:
    _publish_all_and_canonicalize(app_instance, monkeypatch)
    page = _parse(client.get("/tripulantes?sent=1", base_url=CANONICAL).get_data(as_text=True))
    assert page.canonicals == [CANONICAL + "/tripulantes"]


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


def test_pending_pages_are_kept_out_of_the_index(
    client: Any, app_instance: Any, monkeypatch: Any
) -> None:
    _publish_all_and_canonicalize(app_instance, monkeypatch)
    locs = _sitemap_locs(client)
    pending = [t for t in TOGGLEABLE_TOPICS if t.pending]
    assert pending
    for topic in pending:
        assert CANONICAL + topic.path not in locs
        page = _parse(client.get(topic.path, base_url=CANONICAL).get_data(as_text=True))
        assert page.meta["robots"] == ["noindex, follow"]


def test_old_english_urls_redirect_permanently(client: Any) -> None:
    legacy = [t for t in TOGGLEABLE_TOPICS if t.legacy_path]
    assert len(legacy) == 6
    for topic in legacy:
        resp = client.get(topic.legacy_path + "?utm=ig")
        assert resp.status_code == 301
        assert resp.headers["Location"] == topic.path + "?utm=ig"


def test_crew_form_posted_to_the_old_url_is_not_lost(client: Any, app_instance: Any) -> None:
    """A page cached before the rename still posts its form to /crew-program."""
    resp = client.post(
        "/crew-program",
        data={
            "full_name": "Ada Lovelace",
            "email": "ada@example.com",
            "whatsapp": "+54 11 5555 5555",
            "is_adult": "si",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    with app_instance.app_context():
        assert len(CrewApplicationRepository.get_all()) == 1


def test_a_topic_without_a_row_uses_its_default(client: Any, app_instance: Any) -> None:
    """A page added by a deploy is live without anyone opening the admin panel."""
    with app_instance.app_context():
        TopicVisibility.query.filter_by(slug="ballenera").delete()
        db.session.commit()
    assert client.get("/ballenera-rioplatense").status_code == 200


def test_hero_preload_offers_the_same_files_as_the_picture(client: Any) -> None:
    """Different candidates made phones download the hero twice."""
    body = client.get("/").get_data(as_text=True)
    preload = re.search(r'imagesrcset="([^"]+)"', body)
    picture = re.search(r'<source type="image/webp"\s+srcset="([^"]+)"', body)
    assert preload and picture
    assert preload.group(1) == picture.group(1)


def test_topic_header_photo_is_not_lazy(client: Any) -> None:
    body = client.get("/tripulantes").get_data(as_text=True)
    hero = body.split('class="topic-hero__media"', 1)[1].split("</picture>", 1)[0]
    assert 'fetchpriority="high"' in hero
    assert "lazy" not in hero
