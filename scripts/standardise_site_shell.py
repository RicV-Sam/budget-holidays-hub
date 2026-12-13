from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def repair_place_name_encoding(html: str) -> str:
    """Recover UTF-8 place-name bytes previously read as Windows-1252/Latin-1.

    Only candidate words containing a known leading byte are considered. Correct
    accented text either has no candidate byte or fails the strict UTF-8 decode
    and is left intact. Never strip accents or decode the entire document twice.
    """
    def repair(match: re.Match[str]) -> str:
        word = match.group(0)
        if not any(char in word for char in ("\u00c3", "\u00c4", "\u00c5")):
            return word
        try:
            raw = bytearray()
            for char in word:
                try:
                    raw.extend(char.encode("cp1252"))
                except UnicodeEncodeError:
                    raw.extend(char.encode("latin1"))
            return raw.decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            return word

    return re.sub(r"[\w\u0080-\u024f\u2000-\u206f]+", repair, html)

NAV_PATTERN = re.compile(r'<nav\b(?=[^>]*class="site-nav")[^>]*>.*?</nav>', re.S)
FOOTER_PATTERN = re.compile(r'<footer\b(?=[^>]*class="site-footer")[^>]*>.*?</footer>', re.S)
STYLE = '<link rel="stylesheet" href="/assets/css/edition.css">'
SEARCH = '<script type="module" src="/assets/js/find-guide.js" defer></script>'


def site_pages():
    """Only the public, indexable travel site shares this shell."""
    from xml.etree import ElementTree
    from urllib.parse import urlsplit
    for node in ElementTree.parse(ROOT / 'sitemap.xml').iter():
        if node.tag.endswith('}loc'):
            route = urlsplit(node.text).path
            yield route, ROOT / route.strip('/') / 'index.html'


def shell(text, route):
    nav = (ROOT / 'templates/travel-nav.inc').read_text(encoding='utf-8').strip()
    footer = (ROOT / 'templates/travel-footer.inc').read_text(encoding='utf-8').strip()
    if route != '/':
        nav = nav.replace(f'href="{route}"', f'href="{route}" aria-current="page"')
    updated, count = NAV_PATTERN.subn(lambda _: nav, text, count=1)
    if not count:
        raise ValueError(f'No travel navigation found on {route}')
    updated, count = FOOTER_PATTERN.subn(lambda _: footer, updated, count=1)
    if not count:
        raise ValueError(f'No travel footer found on {route}')
    updated = re.sub(r'<html\s+lang="en">', '<html lang="en-GB">', updated, count=1)
    if 'rel="icon"' not in updated:
        updated = re.sub(
            r'(<meta\s+charset="[^"]+"\s*/?>)',
            r'\1\n<link rel="icon" href="/assets/images/logo.svg" type="image/svg+xml">',
            updated,
            count=1,
            flags=re.IGNORECASE,
        )
    updated = re.sub(
        r'<script\s+src="(/assets/js/[^"]+)"\s*></script>',
        r'<script src="\1" defer></script>',
        updated,
    )
    if STYLE not in updated:
        updated = updated.replace('</head>', f'{STYLE}\n</head>', 1)
    if SEARCH not in updated:
        updated = updated.replace('</head>', f'{SEARCH}\n</head>', 1)
    updated = updated.replace('content="#073b4c"', 'content="#102f3c"')
    return repair_place_name_encoding(updated)


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    parser.add_argument('paths', nargs='*', help='Optional URL paths to update')
    args = parser.parse_args()
    changed = []
    for route, file in site_pages():
        if args.paths and route not in args.paths:
            continue
        before = file.read_text(encoding='utf-8')
        after = shell(before, route)
        if after != before:
            changed.append(route)
            if not args.check:
                file.write_text(after, encoding='utf-8', newline='\n')
    if args.check and changed:
        raise SystemExit('Run npm run standardise:shell for ' + ', '.join(changed))
    print(f'Travel shell updates: {len(changed)}')


if __name__ == '__main__':
    main()
