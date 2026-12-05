#!/usr/bin/env python3
"""Unit tests for site-check.py: the lazy search index, the --publisher Organization JSON-LD check and the image budget."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("site_check", HERE / "site-check.py")
sc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sc)

THEME_OPEN = "request.open('GET', '/assets/js/search-data.json', true);"
SHIM = "(function lazySearchIndex(proto) {})(XMLHttpRequest.prototype);"


BASE = "https://x.test"
ORG = {"@context": "https://schema.org", "@type": "Organization", "@id": "https://org.test/#org",
       "name": "Org", "url": "https://org.test/", "sameAs": ["https://a.test/"]}


def ld(node):
    return f'<script type="application/ld+json">{json.dumps(node)}</script>'


def page(name, extra=""):
    return (f'<html lang="en"><head><title>{name}</title>'
            f'<meta name="description" content="About {name}">'
            f'<link rel="canonical" href="{BASE}/{name}">'
            f'<meta property="og:title" content="{name}">'
            f'<meta property="og:image" content="https://cdn.test/og.png">'
            f'{extra}</head><body><p>{name}</p></body></html>')


class SearchIndex(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "assets" / "js").mkdir(parents=True)
        (self.root / "assets" / "js" / "search-data.json").write_text("{}")

    def tearDown(self):
        self.tmp.cleanup()

    def search_fails(self, js=None):
        if js is not None:
            (self.root / "assets" / "js" / "just-the-docs.js").write_text(js)
        fails, _, _ = sc.check(str(self.root), "https://example.org", [])
        return [f for f in fails if "search" in f]

    def test_theme_request_with_shim_passes(self):
        self.assertEqual(self.search_fails(THEME_OPEN + "\n" + SHIM), [])

    def test_eager_index_fails(self):
        fails = self.search_fails(THEME_OPEN)
        self.assertEqual(len(fails), 1)
        self.assertIn("every page", fails[0])

    def test_theme_changed_request_fails(self):
        fails = self.search_fails("fetch('/assets/js/search-data.json');\n" + SHIM)
        self.assertEqual(len(fails), 1)
        self.assertIn("theme", fails[0])

    def test_missing_theme_js_fails(self):
        self.assertEqual(len(self.search_fails()), 1)

    def test_no_search_index_no_rule(self):
        (self.root / "assets" / "js" / "search-data.json").unlink()
        self.assertEqual(self.search_fails(), [])


class Publisher(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "robots.txt").write_text("User-agent: *\nAllow: /\n")

    def tearDown(self):
        self.tmp.cleanup()

    def site(self, pages, publisher=True):
        urls = "".join(f"<url><loc>{BASE}/{n}</loc><lastmod>2026-01-01</lastmod></url>" for n in pages)
        (self.root / "sitemap.xml").write_text(f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
        for n, extra in pages.items():
            (self.root / f"{n}.html").write_text(page(n, extra))
        fails, _, _ = sc.check(str(self.root), BASE, [], publisher=publisher)
        return fails

    def test_page_without_publisher_fails(self):
        fails = self.site({"a": ld(ORG), "b": ""})
        self.assertEqual(fails, ["b.html: no publisher JSON-LD (Organization with @id and sameAs)"])

    def test_every_page_with_one_publisher_passes(self):
        self.assertEqual(self.site({"a": ld(ORG), "b": ld(ORG)}), [])

    def test_publisher_inside_a_graph_counts(self):
        graph = {"@context": "https://schema.org", "@graph": [{"@type": "WebPage"}, ORG]}
        self.assertEqual(self.site({"a": ld(graph)}), [])

    def test_type_list_with_organization_counts(self):
        self.assertEqual(self.site({"a": ld(dict(ORG, **{"@type": ["Organization", "ProfessionalService"]}))}), [])

    def test_reference_or_anonymous_org_is_not_a_publisher(self):
        ref = {"@context": "https://schema.org", "@type": "SoftwareApplication", "author": {"@id": ORG["@id"]}}
        anon = {"@context": "https://schema.org", "@type": "Organization", "name": "Org"}
        fails = self.site({"a": ld(ref) + ld(anon)})
        self.assertEqual(fails, ["a.html: no publisher JSON-LD (Organization with @id and sameAs)"])

    def test_two_sameas_lists_fail(self):
        other = dict(ORG, sameAs=["https://b.test/"])
        fails = self.site({"a": ld(ORG), "b": ld(other)})
        self.assertEqual(len(fails), 2)
        self.assertTrue(all("differs from another page" in f for f in fails), fails)

    def test_alternate_name_fails(self):
        fails = self.site({"a": ld(dict(ORG, alternateName=["Org Two"]))})
        self.assertEqual(fails, ["a.html: publisher has alternateName, one brand spelling"])

    def test_noindex_page_needs_no_publisher(self):
        self.assertEqual(self.site({"a": ld(ORG), "b": '<meta name="robots" content="noindex">'}), [])

    def test_without_flag_no_publisher_is_fine(self):
        self.assertEqual(self.site({"a": ""}, publisher=False), [])

    def test_without_flag_no_publisher_rule_runs(self):
        other = dict(ORG, sameAs=["https://b.test/"], alternateName=["Org Two"])
        self.assertEqual(self.site({"a": ld(ORG), "b": ld(other)}, publisher=False), [])

    def test_publisher_ref_without_id_fails(self):
        art = {"@context": "https://schema.org", "@type": "WebPage", "publisher": {"@type": "Organization", "name": "Org"}}
        fails = self.site({"a": ld(ORG) + ld(art)})
        self.assertEqual(fails, ["a.html: a publisher reference has no @id of the page's Organization"])

    def test_publisher_ref_with_id_passes(self):
        art = {"@context": "https://schema.org", "@type": "WebPage", "publisher": {"@id": ORG["@id"], "@type": "Organization"}}
        self.assertEqual(self.site({"a": ld(ORG) + ld(art)}), [])


class ImageBudget(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "img").mkdir()
        (self.root / "img" / "small.webp").write_bytes(b"x" * 1000)
        (self.root / "img" / "big.png").write_bytes(b"x" * 300 * 1024)

    def tearDown(self):
        self.tmp.cleanup()

    def image_fails(self, body, name="index.html", pages=("index.html",), kb=100):
        (self.root / name).write_text(f'<html lang="en"><head><title>t</title></head><body>{body}</body></html>')
        fails, _, _ = sc.check(str(self.root), BASE, ["*"], image_pages=list(pages), max_image_kb=kb)
        return [f for f in fails if "image" in f]

    def test_oversized_image_fails(self):
        self.assertEqual(self.image_fails('<img src="/img/big.png">'),
                         ["index.html: image /img/big.png is 300 KB, budget 100 KB"])

    def test_small_image_passes(self):
        self.assertEqual(self.image_fails('<img src="/img/small.webp">'), [])

    def test_srcset_candidate_counts(self):
        fails = self.image_fails('<picture><source srcset="/img/big.png 2x, /img/small.webp 1x"><img src="/img/small.webp"></picture>')
        self.assertEqual(fails, ["index.html: image /img/big.png is 300 KB, budget 100 KB"])

    def test_page_outside_glob_is_not_checked(self):
        self.assertEqual(self.image_fails('<img src="/img/big.png">', name="other.html"), [])

    def test_no_budget_no_rule(self):
        self.assertEqual(self.image_fails('<img src="/img/big.png">', kb=None), [])


if __name__ == "__main__":
    unittest.main()
