"""Check that readers can follow links and verify the example package prices."""
from datetime import date
from html import unescape
import json
from pathlib import Path
import re
import unittest
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1]


class TravelRelease(unittest.TestCase):
    def test_directory_and_search_coverage(self):
        routes = {urlsplit(node.text).path for node in ElementTree.parse(ROOT / 'sitemap.xml').iter()
                  if node.tag.endswith('}loc')}
        expected = set()
        for hub in ('/visit-uk/', '/guides/'):
            page = (ROOT / hub.strip('/') / 'index.html').read_text(encoding='utf-8')
            links = {urlsplit(urljoin(hub, link)).path for link in re.findall(r'<a\s[^>]*?href="([^"]+)"', page)}
            children = {r for r in routes if r.startswith(hub) and r != hub}
            self.assertEqual(children - links, set(), f'Missing static links on {hub}')
            expected.update(children)
        guides = json.loads((ROOT / 'assets/guide-index.json').read_text(encoding='utf-8'))
        self.assertCountEqual((row[0] for row in guides), expected)
        self.assertTrue(all(title.strip() for _, title, _ in guides))

    def test_package_table_matches_research(self):
        source = ROOT / 'data/package-price-observations-2026-12-13.json'
        observations = json.loads(source.read_text(encoding='utf-8'))['examples']
        page = (ROOT / 'guides/cheap-all-inclusive-holidays-uk/index.html').read_text(encoding='utf-8')
        rows = [unescape(row) for row in re.findall(r'<tr\b.*?</tr>', page, re.S) if 'travelsupermarket.com/' in row]
        self.assertEqual(len(rows), len(observations))
        for example in observations:
            with self.subTest(hotel=example['property']):
                matches = [s for s in rows if example['property'] in s]
                self.assertEqual(len(matches), 1)
                row = matches[0]
                self.assertIn(example['source'], row)
                self.assertIn(example['country'], row)
                self.assertIn(f"£{example['from_gbp_per_person']:,}", row)
                travel = date.fromisoformat(example['departure_date'])
                self.assertIn(travel.strftime('%d %b %Y'), row)
