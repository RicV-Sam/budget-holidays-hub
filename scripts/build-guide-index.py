"""Build the local, privacy-preserving search index from canonical articles."""
import argparse
import html
import json
import re
from standardise_site_shell import ROOT, site_pages

SYNONYMS = {
    "mauritius": "resort grand baie le meridien ebony forest beach hotels",
    "gatwick": "train transfer",
    "supermarkets": "grocery groceries meals",
    "heathrow": "train Elizabeth line Piccadilly airport",
    "7-days": "week travel",
    "cheap-family": "children",
    "travel-essentials": "packing",
    "morocco": "agadir marrakech essaouira",
    "all-inclusive": "allinclusive",
    "greece-vs": "family allinclusive",
    "turkey": "turkiye",
    "lands-end": "sennen cornwall parking",
    "under-500": "spend cap",
    "spain-all-inclusive": "salou benidorm",
    "turkey-all-inclusive": "antalya dalaman",
    "portugal-all-inclusive": "alvor albufeira",
    "greece-all-inclusive": "rhodes kos",
    "cyprus-all-inclusive": "paphos protaras",
}


def build():
    guides = []
    for route, file in site_pages():
        if not route.startswith(('/guides/', '/visit-uk/')) or route.count('/') != 3:
            continue
        source = file.read_text(encoding="utf-8")
        title = html.unescape(re.search(r'<title>(.*?)</title>', source, re.S)[1])
        title = re.sub(r' \| Budget (Holidays Hub|Travel Guide)$', '', title)
        place = re.fullmatch(r'/guides/cheap-holidays-(.+)-from-uk/', route)
        if place and 'all-inclusive' not in route and place[1] not in ('mauritius','morocco'):
            name = place[1].replace('-', ' ').title().replace('Sharm El Sheikh', 'Sharm el Sheikh')
            title = name.replace('Zante', 'Zante (Zakynthos)') + ' · Holidays from the UK'
        tags = ' '.join(v for k, v in SYNONYMS.items() if k in route)
        guides.append([route, title, tags])
    guides.sort(key=lambda r: (0 if ('uk-trip-cost' in r[0] or 'greece-vs-turkey' in r[0]) else 1, r[1]))
    return json.dumps(guides, ensure_ascii=False, separators=(',', ':')) + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    out = ROOT / 'assets' / 'guide-index.json'
    result = build()
    if args.check:
        if not out.exists() or out.read_text(encoding='utf-8') != result:
            raise SystemExit('Guide index out of date. Run python scripts/build-guide-index.py.')
    else:
        out.write_text(result, encoding='utf-8', newline='\n')
