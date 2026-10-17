"""Check the shared risks found in the October evidence pack, including _site."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

SOURCE = Path(__file__).resolve().parents[1]
HOST = 'budgetholidayshub.com'


class Document(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids, self.links, self.assets, self.scripts = set(), [], [], []
        self.feed(text)

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if attrs.get('id'):
            self.ids.add(attrs['id'])
        if tag == 'a' and attrs.get('href'):
            self.links.append(attrs['href'])
        if tag in ('img', 'script') and attrs.get('src'):
            self.assets.append(attrs['src'])
        if tag == 'script' and attrs.get('src'):
            self.scripts.append(attrs['src'])
        if tag == 'meta' and (attrs.get('property') in ('og:image', 'og:image:url') or attrs.get('name') == 'twitter:image'):
            if attrs.get('content'):
                self.assets.append(attrs['content'])
        if tag == 'link' and attrs.get('rel') in ('stylesheet', 'icon') and attrs.get('href'):
            self.assets.append(attrs['href'])


def image_urls(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from image_urls(item)
    elif isinstance(value, dict):
        for key in ('url', 'contentUrl'):
            if key in value:
                yield from image_urls(value[key])


def schema_images(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if key in ('image', 'logo', 'thumbnailUrl'):
                yield from image_urls(item)
            else:
                yield from schema_images(item)
    elif isinstance(value, list):
        for item in value:
            yield from schema_images(item)


def check(root):
    errors = []
    baseline = json.loads((SOURCE / 'docs/seo-2026-10-17/baseline.json').read_text(encoding='utf-8'))
    urls = [e.text for e in ElementTree.parse(root / 'sitemap.xml').iter() if e.tag.endswith('}loc')]
    if set(urls) != set(baseline['sitemap_urls']) or len(urls) != len(set(urls)):
        errors.append('Sitemap URL set changed or duplicated without an explicit route decision.')
    docs = {}
    for url in urls:
        file = root / unquote(urlsplit(url).path).lstrip('/') / 'index.html'
        text = file.read_text(encoding='utf-8')
        doc = Document(text)
        docs[urlsplit(url).path] = doc
        if re.search(r'[\u00c3\u00c4\u00c5][\u0080-\u00bf\u2010-\u203f]|\ufffd', text):
            errors.append(f'{url}: corrupted encoding')
        loaders = [src for src in doc.scripts if 'googletagmanager.com/gtag/js' in src]
        configs = re.findall(r'gtag\(\s*[\'"]config[\'"]\s*,\s*[\'"]G-VEDYHTE156[\'"]', text)
        if len(loaders) != 1 or len(configs) != 1:
            errors.append(f'{url}: expected exactly one incumbent analytics loader/config')
        for anchor in re.findall(r'<a\b[^>]*>.*?</a>', text, re.S):
            if 'Back to all Budget Holiday Guides' in anchor and not re.search(r'href=[\'"]/guides/[\'"]', anchor):
                errors.append(f'{url}: misleading guide-return destination')
        if 'Nearby Budget Destinations' in text:
            errors.append(f'{url}: legacy arbitrary nearby module remains')
        for raw in re.findall(r'<script\b[^>]*type=[\'"]application/ld\+json[\'"][^>]*>(.*?)</script>', text, re.S):
            doc.assets.extend(schema_images(json.loads(raw)))
        for src in doc.assets:
            parsed = urlsplit(src)
            if parsed.netloc and parsed.netloc != HOST:
                continue
            asset = root / unquote(parsed.path).lstrip('/')
            if not asset.is_file():
                errors.append(f'{url}: missing local asset {src}')
    for page_path, doc in docs.items():
        for href in doc.links:
            parsed = urlsplit(href)
            if parsed.scheme not in ('', 'http', 'https') or (parsed.netloc and parsed.netloc != HOST):
                continue
            target = parsed.path or page_path
            if target in docs and parsed.fragment and unquote(parsed.fragment) not in docs[target].ids:
                errors.append(f'{page_path}: missing fragment target {href}')
    for relative, digest in baseline['archive_source_hashes'].items():
        file = root / relative
        if not file.is_file() or hashlib.sha256(file.read_bytes().replace(b'\r\n', b'\n')).hexdigest() != digest:
            errors.append(f'Archive unexpectedly changed: {relative}')
    print(f'Evidence checks: {len(urls)} sitemap pages, metadata/body/script assets, fragments, analytics and {len(baseline["archive_source_hashes"])} unchanged archive pages.')
    if errors:
        print('\n'.join(errors))
        raise SystemExit(1)
    print('Evidence release checks passed.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=SOURCE)
    check(parser.parse_args().root.resolve())
