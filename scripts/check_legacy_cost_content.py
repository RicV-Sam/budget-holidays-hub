"""Validate BHH-01/BHH-02 withdrawals and the static content migration.

Run with: python scripts/check_legacy_cost_content.py
Numeric trip arithmetic is tested in the calculator's shared model checks.
"""

from __future__ import annotations

import html
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

from repair_legacy_destination_costs import transform

ROOT = Path(__file__).resolve().parents[1]


def structured_strings(value):
    if isinstance(value, dict):
        for item in value.values():
            yield from structured_strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from structured_strings(item)
    elif isinstance(value, str):
        yield value


class ArticleText(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_article = False
        self.text = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "article":
            self.in_article = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "article":
            self.in_article = False

    def handle_data(self, data: str) -> None:
        if self.in_article:
            self.text.append(data)


class LegacyCostReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads((ROOT / "data/legacy-destination-cost-review.json").read_text(encoding="utf-8"))
        cls.owned = [record for record in cls.manifest["pages"] if record["handler"] == "shared-content"]

    def test_inventory_has_unique_affected_pages_and_honest_source_status(self) -> None:
        records = self.manifest["pages"]
        self.assertEqual(len(records), 58)
        self.assertEqual(len(self.owned), 57)
        self.assertEqual(len({record["path"] for record in records}), 58)
        self.assertIn("unknown", self.manifest["source_status"])
        self.assertTrue(all(record["quote_records"] == [] for record in records))

    def test_withdrawn_amounts_do_not_remain_in_article_or_structured_answers(self) -> None:
        for record in self.owned:
            with self.subTest(page=record["path"]):
                source = (ROOT / record["path"]).read_text(encoding="utf-8")
                self.assertNotRegex(html.unescape(source), r"£\s*\d")
                self.assertNotRegex(source, r"\b\d+(?:[-–]\d+)?%")
                self.assertNotIn("Based on recent price checks", source)
                self.assertNotIn("A typical budget trip to", source)
                self.assertNotIn("typical total holiday prices starting from", source)
                for payload in re.findall(r'<script\b[^>]*type="application/ld\+json"[^>]*>([\s\S]*?)</script>', source):
                    for text in structured_strings(json.loads(payload)):
                        self.assertNotRegex(text, r"£\s*\d")
                        self.assertNotRegex(text, r"\b\d+(?:[-–]\d+)?%")

    def test_all_inclusive_identity_matches_its_dedicated_url(self) -> None:
        for country in ("Cyprus", "Greece", "Italy", "Portugal", "Spain", "Turkey"):
            slug = f"cheap-holidays-{country.lower()}-all-inclusive-from-uk"
            with self.subTest(page=slug):
                source = (ROOT / "guides" / slug / "index.html").read_text(encoding="utf-8")
                title = f"All-Inclusive {country} From The UK: Compare Resort Quotes"
                self.assertEqual(html.unescape(re.search(r'<title>(.*?)</title>', source, re.S)[1]), title)
                h1 = html.unescape(re.search(r'<h1\b[^>]*>(.*?)</h1>', source, re.S)[1]).strip()
                self.assertEqual(h1, title)
                for marker in ('property="og:title"', 'name="twitter:title"'):
                    tag = re.search(r'<meta\b(?=[^>]*' + marker + r')[^>]*>', source)[0]
                    self.assertEqual(html.unescape(re.search(r'content="([^"]*)"', tag)[1]), title)
                blocks = [json.loads(payload) for payload in re.findall(r'<script\b[^>]*type="application/ld\+json"[^>]*>([\s\S]*?)</script>', source)]
                article = next(block for block in blocks if block.get("@type") == "Article")
                breadcrumb = next(block for block in blocks if block.get("@type") == "BreadcrumbList")
                self.assertEqual(article["headline"], title)
                self.assertEqual(breadcrumb["itemListElement"][-1]["name"], title)
                self.assertIn(f'href="https://budgetholidayshub.com/guides/{slug}/" rel="canonical"', source)

    def test_migration_repairs_unicode_escaped_all_inclusive_schema(self) -> None:
        fixture = r'''<head><link href="https://budgetholidayshub.com/guides/cheap-holidays-turkey-all-inclusive-from-uk/" rel="canonical"/>
<title>Old title</title><meta property="og:title" content="Old title"><meta name="twitter:title" content="Old title">
<script type="application/ld+json">{"@type":"Article","headline":"5-Star Deals from \u00a3350"}</script></head>
<article><h1>Turkey From The UK</h1><div data-cost-model="current-quotes"></div><p>Keep the destination advice.</p></article>'''
        result = transform(fixture, "Turkey")
        payload = re.search(r'<script type="application/ld\+json">(.*?)</script>', result, re.S)[1]
        article = json.loads(payload)
        self.assertEqual(article["headline"], "All-Inclusive Turkey From The UK: Compare Resort Quotes")
        self.assertNotIn("£350", " ".join(structured_strings(article)))
        self.assertIn("Keep the destination advice.", result)
        self.assertEqual(result, transform(result, "Turkey"))

    def test_each_cost_model_is_explicit_and_not_a_repriced_table(self) -> None:
        for record in self.owned:
            with self.subTest(page=record["path"]):
                source = (ROOT / record["path"]).read_text(encoding="utf-8")
                self.assertEqual(source.count('data-cost-model="current-quotes"'), 1)
                for expected in ("per room per night", "paid nights", "per person per day", "trip days", "Unknown costs are not zero", 'href="/calculator/"', 'href="/planner/"'):
                    self.assertIn(expected, source)
                self.assertEqual(source, transform(source, record["destination"]))

    def test_destination_content_and_identity_are_preserved(self) -> None:
        # Representative distinct advice must survive the shared cost repair.
        features = {
            "cheap-holidays-cambodia-from-uk": ("Angkor Wat", "Kampot"),
            "cheap-holidays-krakow-from-uk": ("Kazimierz", "Milk Bars"),
            "cheap-holidays-santorini-from-uk": ("Oia", "black-sand beaches"),
            "cheap-holidays-bali-from-uk": ("Warung", "Nasi Campur"),
        }
        for slug, words in features.items():
            with self.subTest(page=slug):
                source = (ROOT / "guides" / slug / "index.html").read_text(encoding="utf-8")
                for word in words:
                    self.assertIn(word, source)
                self.assertIn(f'https://budgetholidayshub.com/guides/{slug}/', source)

    def test_faq_repair_does_not_consume_adjacent_headings_or_links(self) -> None:
        fixture = '''<article><aside class="content-status">Old status</aside>
<div class="cost-breakdown-wrapper"><table><tr><td>Room/night</td><td>£90</td></tr><tr><td>Food/person/day</td><td>£17</td></tr></table><p>Based on recent price checks</p></div>
<h3>Related Guides</h3><ul><li><a href="/guides/cheap-holidays-cambodia-from-uk/">Cambodia</a></li></ul>
<h3>How much does a trip to Example cost from the UK?</h3><p>A typical budget trip costs £90 daily.</p>
<h3>What can I do in the old town?</h3><p>Keep this destination-specific answer.</p></article>'''
        result = transform(fixture, "Example")
        self.assertNotIn("£90", result)
        self.assertNotIn("£17", result)
        self.assertIn('<h3>Related Guides</h3><ul><li><a href="/guides/cheap-holidays-cambodia-from-uk/">Cambodia</a></li></ul>', result)
        self.assertIn("Keep this destination-specific answer.", result)
        self.assertIn("This guide no longer publishes an unsupported daily estimate", result)
        self.assertEqual(result, transform(result, "Example"))

    def test_shortlist_is_not_a_hidden_or_visible_ranked_dataset(self) -> None:
        source = (ROOT / "guides/cheapest-holiday-destinations-from-uk-2026/index.html").read_text(encoding="utf-8")
        parser = ArticleText()
        parser.feed(source)
        text = " ".join(parser.text)
        for removed in ("Expert Value Rankings", "Human Experience Signal", "18 of the 20", "Value-for-Money index", "year-round averages", '"@type": "ItemList"', "30%", "22%", "£140"):
            self.assertNotIn(removed, source)
        self.assertIn("editorial shortlist", text)
        self.assertIn("three paid nights", text)
        self.assertIn("seven paid nights", text)
        self.assertIn("unknown", text)
        self.assertEqual(len(re.findall(r"<h1\b", source)), 1)
        for anchor in ("comparisons", "ranking", "under500", "cheapest-right-now", "300-500-value", "summary-table", "comparison"):
            self.assertIn(f'id="{anchor}"', source)
        paths = set(re.findall(r'href="(/guides/[^"#]+/)"', source))
        for path in paths:
            self.assertTrue((ROOT / path.lstrip("/") / "index.html").is_file(), path)


if __name__ == "__main__":
    unittest.main(verbosity=2)
