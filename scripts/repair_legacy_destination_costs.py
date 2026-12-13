"""Withdraw unrecoverable legacy destination price assertions (BHH-01/BHH-02).

This is an explicit, one-time content migration, not a destination price
generator. Its manifest preserves the original observed table values. New
destination prices require dated quote records and explicit cost units.
"""

from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data/legacy-destination-cost-review.json"

STATUS = """<aside class="content-status" aria-label="Guide review status">
  <strong>Cost figures withdrawn for review.</strong>
  Earlier amounts did not have recoverable dated quote records or clear room/person units.
  Build a budget from current quotes for your party and dates. The destination advice
  below is not a fresh fare, route or entry-rule check.
  <a href="/how-we-research/">How we review guides</a>.
</aside>"""


def quote_checklist(name: str) -> str:
    return f"""<div class="cost-breakdown-wrapper" data-cost-model="current-quotes">
<h2>Build your {html.escape(name)} budget from quotes</h2>
<p>There is no verified current daily or weekly price for this guide. Use the same dates,
party and inclusions when comparing options; keep unquoted items marked as unknown.</p>
<table class="cost-table">
<caption>Cost units to record before adding up your trip</caption>
<thead><tr><th scope="col">Item</th><th scope="col">What to enter</th></tr></thead>
<tbody>
<tr><th scope="row">Return travel</th><td>The whole-party return quote, including the bags and seats you select.</td></tr>
<tr><th scope="row">Accommodation</th><td>Price per room per night × rooms × paid nights. Confirm occupancy, board and any local charges.</td></tr>
<tr><th scope="row">Meals</th><td>Your allowance per person per day × people × trip days. Count only meals and drinks outside the board you already paid for.</td></tr>
<tr><th scope="row">Other trip costs</th><td>Transfers, local travel, activities, insurance and required extras for the whole party, plus any optional contingency.</td></tr>
</tbody>
</table>
<p>Add these once for the party total, then divide by the number of travellers for a
per-person comparison. Trip days and paid nights can differ. Unknown costs are not zero.
Use the <a href="/calculator/">editable trip calculator</a> and
<a href="/planner/">comparison worksheet</a> to record your figures.</p>
</div>"""


def replace_faq(html_text: str) -> str:
    """Replace repeated unsupported assertions while retaining visible useful Q&A."""
    pair = re.compile(r"(<h3\b[^>]*>)([^<]*)(</h3>)\s*<p\b[^>]*>([\s\S]*?)</p>", re.I)

    def replace(match: re.Match[str]) -> str:
        question = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", match[2])).split())
        answer = None
        if question.startswith("How much does a trip to"):
            answer = 'Use current return-travel and accommodation quotes for your dates and party, then add meals, transfers, activities and required extras. This guide no longer publishes an unsupported daily estimate. <a href="/calculator/">Add your own figures in the calculator</a>.'
        elif question.startswith("How much does a holiday to"):
            question = "What should I include when comparing holiday quotes?"
            answer = "Match the trip days, paid nights, party, room and board. Check baggage, transfers, local charges and cancellation terms, then add costs excluded from each quote. A package headline and a flight-only fare are different products."
        elif question.startswith("What is the cheapest time to visit"):
            answer = "There is no verified cheapest month in this guide. Compare the same trip across dates you can actually travel, allowing for weather, opening times and your departure airport. Record the full total rather than assuming a low-season date wins."
        elif question.startswith("Are there budget flights from the UK"):
            answer = "Check current schedules and fares for your dates, including connections where needed. Compare return fares with the bags, seats, airport access and transfers you need; this guide does not verify a currently operating airline or cheapest route."
        elif question.startswith("Which UK airports offer the cheapest flights"):
            answer = "No departure airport is verified as cheapest here. Compare airports you can reach, including ground transport, parking or an overnight stay, as well as the return flight fare and arrival time."
        if answer is None:
            return match[0]
        return f"<h3>{html.escape(question)}</h3>\n<p>{answer}</p>"

    return pair.sub(replace, html_text)


def finish_claim_repairs(result: str) -> str:
    """Targeted unrecorded numeric claims outside the shared price block."""
    result = replace_faq(result)
    replacements = {
        "The wet season brings lush green landscapes and the lowest prices for accommodation, often with 50% discounts on luxury hotels.": "The wet season can change what you can do outdoors. Compare cancellation terms and weather suitability alongside accommodation quotes, rather than assuming a fixed discount.",
        "Book excursions locally on the beach rather than through the hotel to save 30% or more.": "Compare excursion operators on itinerary, insurance, cancellation terms and price before booking.",
        "Stay on the 'Black Beach' side of the island for 50% cheaper accommodation than Oia.": "Compare accommodation around the black-sand beaches with Oia, including the transport needed for your planned visits.",
        "You can get a huge plate of Nasi Campur or Mie Goreng for just &pound;2-&pound;3.": "Compare menus for dishes such as Nasi Campur or Mie Goreng before setting your food allowance.",
        "At around &pound;4-&pound;6 per day, scooters are the most affordable way to explore.": "Compare legal, insured transport options for the journeys you plan; a low hire quote alone does not establish the safest or cheapest total.",
        "Hawker Centres are a UNESCO-recognized way to eat world-class food for under &pound;5.": "Compare individual hawker-stall menus when setting a food allowance; prices and opening hours vary.",
        "January, February, and November are typically the cheapest months to visit Amsterdam, offering the lowest hotel rates and most affordable flights.": "If those dates suit you, compare Amsterdam quotes in January, February and November with your preferred dates; no cheapest month is verified here.",
        "The cheapest months for Lanzarote are typically January to March, and late autumn in November.": "Compare Lanzarote quotes for January to March and November if these dates suit you; no cheapest month is verified here.",
        "January, February, and November are the cheapest months to find deals for Sharm El Sheikh.": "Compare Sharm el-Sheikh quotes for January, February and November against your preferred dates; no cheapest month is verified here.",
        "The cheapest months are November and January, avoiding the busy Carnival period in February.": "Compare quotes for November and January if those dates suit you, and check the dates of events that may affect availability.",
        "Avoiding school holidays is the key to finding the lowest prices for these popular islands.": "If you can travel outside school holidays, compare those dates too; use complete quotes rather than assuming a saving.",
        "offers the lowest prices for accommodation in Cape Town": "is a period to compare Cape Town accommodation quotes if it suits your plans",
        "but expect to pay 15-20% more for dining": "compare restaurant menus and your planned activities before deciding on a food budget",
        "Staying in a hotel just a 10-minute walk back from the beach can save you up to 40% while keeping you close to the action.": "Compare hotels away from the beachfront with beachfront options, including walking routes and the transport you will need.",
        "The Full 2026 Value Rankings": "The 2026 Destination Shortlist",
    }
    for old, new in replacements.items():
        result = result.replace(old, new)
    # Preserve Krakow's specific neighbourhood and food advice, without a price crown.
    result = re.sub(r'<p><strong>Yes\.</strong> Krakow is currently the absolute price leader[\s\S]*?</p>', '<p>Krakow is an option to compare if you want an Old Town and neighbourhood-focused city break. The right choice depends on your dates, airport, accommodation and planned activities; no current price ranking is verified here.</p>', result)
    result = re.sub(r'Krakow from the UK is consistently ranked as one of Europe\'s best-value destinations, where your travel budget goes significantly further than in almost any other major city\.', 'For a Krakow city break, compare accommodation locations and the cost of your planned visits before choosing a flight.', result)
    result = re.sub(r'<li><strong>Best for Under &pound;300:</strong>[\s\S]*?</li>', '<li><strong>City-break comparison:</strong> Price the same number of nights and the same party in Krakow, Budapest and Prague before choosing.</li>', result)
    result = result.replace('Hearty, high-quality Polish food for roughly half the price of London or Manchester.', 'Compare milk bars, markets and restaurant menus when choosing where to eat.')
    result = re.sub(r'<li\b[^>]*><strong>Target Price:</strong>[\s\S]*?</li>', '<li><strong>Compare the full package:</strong> Match nights, party, room, board, baggage and transfers before comparing resort prices.</li>', result)
    result = re.sub(r'<li><strong>Best Timing:</strong>[\s\S]*?</li>', '<li><strong>Dates to compare:</strong> Compare late September with your other possible dates, checking weather suitability and the current quote rather than assuming a discount.</li>', result)
    result = result.replace('Antalya is the global capital of all-inclusive value - book early for the best 2026 rates.', 'Compare Antalya and Dalaman packages for the same room, board and travel dates; booking earlier is not a price guarantee.')
    result = re.sub(r'Cheap All Inclusive Turkey 2026: 5-Star Deals from (?:£|&pound;)350', 'All-Inclusive Turkey From The UK: Compare Resort Quotes', result)
    result = re.sub(r'Find the absolute cheapest 2026 Turkey all-inclusive (?:holidays|deals)\. Expert tips on Antalya vs Bodrum, flight hacks, and how to save (?:£|&pound;)150\+ on your resort stay\.', 'Compare all-inclusive Turkey holidays from the UK. Check the resort, room, board, baggage and transfers against current quotes for your party and dates.', result)
    return result


# Preserve reviewed search summaries when applying the earlier cost migration.
PACKAGE_DESCRIPTIONS = {
    "Turkey": "Check the airport, coach time and restaurant rules before booking an all-inclusive holiday in Turkey. See a Gatwick example and compare two quotes.",
    "Cyprus": "Compare Paphos and Protaras all-inclusive holidays from the UK. Check airport transfers, room choices and meal times against two dated Gatwick examples.",
    "Greece": "Choosing an all-inclusive Greek island holiday? Check room fees, island airports and the meals you will miss. Includes a seven-night Crete example from Gatwick.",
    "Spain": "Compare all-inclusive trips to Tenerife and mainland Spain. Check room occupancy and transfer costs, then compare seven-night quotes from the UK.",
    "Portugal": "Compare all-inclusive holidays to Portugal from the UK. Count lunches away from the hotel, check transfers and see a February example in Madeira."
}


def repair_all_inclusive_identity(source: str, name: str) -> str:
    """Keep each dedicated all-inclusive guide distinct from its country guide."""
    if not re.search(r'<link\b[^>]*href="https://budgetholidayshub\.com/guides/cheap-holidays-[^"/]+-all-inclusive-from-uk/"[^>]*rel="canonical"', source):
        return source
    title = f"All-Inclusive {name} From The UK: Compare Resort Quotes"
    description = f"Compare all-inclusive {name} holidays from the UK. Check the resort, room, board, baggage and transfers against current quotes for your party and dates."
    description = PACKAGE_DESCRIPTIONS.get(name, description)
    result = re.sub(r'<title>[\s\S]*?</title>', lambda _: '<title>' + html.escape(title) + '</title>', source, count=1)
    result = re.sub(r'<h1\b[^>]*>[\s\S]*?</h1>', lambda _: '<h1>' + html.escape(title) + '</h1>', result, count=1)
    result = re.sub(r'<li aria-current="page">[\s\S]*?</li>', lambda _: '<li aria-current="page">' + html.escape(title) + '</li>', result, count=1)
    # Retain a later editorial update when rerunning the October migration.
    visible_date = re.search(r'<p class="last-updated">[^<]*<time datetime="(\d{4}-\d{2}-\d{2})"', result)
    modified = max("2026-10-17", visible_date[1] if visible_date else "")
    if modified == "2026-10-17":
        result = re.sub(r'<p class="last-updated">[\s\S]*?</p>', '<p class="last-updated">Last updated (all-inclusive guide identity and price-claim review): <time datetime="2026-10-17">17 October 2026</time></p>', result, count=1)

    def metadata(match: re.Match[str]) -> str:
        tag = match[0]
        key = re.search(r'(?:name|property)="([^"]+)"', tag)
        if key is None:
            return tag
        value = title if key[1] in ("og:title", "twitter:title") else description if key[1] in ("description", "og:description", "twitter:description") else None
        if value is None:
            return tag
        return re.sub(r'content="[^"]*"', lambda _: 'content="' + html.escape(value, quote=True) + '"', tag)

    result = re.sub(r'<meta\b[^>]*>', metadata, result)

    def structured_data(match: re.Match[str]) -> str:
        # Parse first: JSON can encode the withdrawn pound sign as \\u00a3.
        payload = json.loads(match[1])
        if payload.get("@type") == "Article":
            payload.update(headline=title, description=description, dateModified=modified)
        elif payload.get("@type") == "BreadcrumbList":
            payload["itemListElement"][-1]["name"] = title
        else:
            return match[0]
        return '<script type="application/ld+json">\n' + json.dumps(payload, ensure_ascii=False, indent=2) + '\n</script>'

    return re.sub(r'<script\b[^>]*type="application/ld\+json"[^>]*>([\s\S]*?)</script>', structured_data, result)


def transform(source: str, name: str) -> str:
    # Never rebuild an already migrated cost block; the remaining repairs are idempotent.
    if 'data-cost-model="current-quotes"' in source:
        return repair_all_inclusive_identity(finish_claim_repairs(source), name)
    if "Based on recent price checks" not in source:
        raise ValueError("Expected legacy price-check assertion was not found")
    result, count = re.subn(
        r'<div class="cost-breakdown-wrapper">[\s\S]*?</div>',
        lambda _: quote_checklist(name), source, count=1,
    )
    if count != 1:
        raise ValueError("Expected one legacy cost block")
    result = re.sub(r'<aside class="content-status"[^>]*>[\s\S]*?</aside>', lambda _: STATUS, result, count=1)
    result = re.sub(
        r'<p class="intro-summary">[\s\S]*?</p>',
        lambda _: f'<p class="intro-summary">Planning a trip to {html.escape(name)} from the UK? Use this guide to compare areas and travel options, then price the trip for your own dates and party. There is no verified current package, flight or daily-cost quote on this page.</p>',
        result, count=1,
    )
    # These are repeated fields, not validated observations or live quotations.
    facts = {
        "Daily budget:": ("Budget basis:", "Current quotes for your own party and travel dates"),
        "Cheapest month:": ("Dates:", "Compare dates you can travel; no cheapest month is verified"),
        "Flights from UK:": ("Flight budget:", "Use a current return quote including the extras you need"),
    }
    for old, (label, text) in facts.items():
        result = re.sub(
            r'<li>\s*<strong>\s*' + re.escape(old) + r'\s*</strong>[\s\S]*?</li>',
            lambda _, label=label, text=text: f"<li><strong>{label}</strong> {text}</li>", result,
        )
    result = result.replace("Quick Budget Travel Facts", "Trip planning checklist").replace("Price snapshot", "Trip planning checklist")
    result = result.replace("Best budget area:", "Areas to compare:")
    result = result.replace("Cheapest Airports To Fly From The UK", "UK Airports To Compare")
    result = result.replace("Cheapest Time To Visit", "Travel Dates To Compare For")
    result = re.sub(r"The cheapest months to visit ([^<]+?) from the UK are:", "If your dates are flexible, compare quotes for these travel periods:", result)
    result = re.sub(r"([^<>]+?) are the cheapest months to visit ([^<>]+?) from the UK\.", r"Compare quotes for \1 if those dates suit your trip; they are not verified cheapest months.", result)
    result = re.sub(r"Thanks to the high volume of low-cost carriers and competitive package deals available from major UK airports, reaching this part of the world is more affordable than ever before\.", "Compare the available routes, connection times and full return fares before choosing your departure airport.", result)
    result = result.replace("for a fraction of the cost of other major global hubs", "while comparing the costs of their chosen areas and activities")
    return repair_all_inclusive_identity(finish_claim_repairs(result), name)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if this migration would change a page")
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    changed = []
    for record in manifest["pages"]:
        if record["handler"] != "shared-content":
            continue
        path = ROOT / record["path"]
        source = path.read_text(encoding="utf-8")
        result = transform(source, record["destination"])
        if result != source:
            changed.append(record["path"])
            if not args.check:
                path.write_text(result, encoding="utf-8", newline="\n")
    print(f"{'Pending' if args.check else 'Migrated'}: {len(changed)} legacy destination pages")
    if args.check and changed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
