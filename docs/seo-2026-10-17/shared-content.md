# BHH-01 / BHH-02: shared legacy costs and destination shortlist

Implementation review date: 17 October 2026. Baseline: `fc9064c`. Local review only; no commit, push or deployment performed by this task.

## Reproduced evidence and cause

**Confirmed:** 58 committed destination HTML pages include the statement “Based on recent price checks” and the same budget value in their accommodation/night and food/day rows. The three supplied examples reproduce: Paris £72/£72, New York £105/£105, Cambodia £22/£22. The manifest records every affected path and the original table cells, including their original ambiguous units. These are withdrawn historical assertions, not usable price observations.

**Unknown:** the original intended mapping of accommodation, food and total daily costs. Current `data/` contains recipe and travel-funding data, not destination quotes. The current scripts/templates and reachable history do not provide a destination generator or dated platform quote dataset. The earliest reachable import, `3745162257860e12fc45e0977cc63f75f7ffed46` (“Clone budget from main repo”), already contains the duplicated table pattern and research assertion. Later history includes shell/encoding/schema work and the authority-refocus notice. There is insufficient evidence to identify a faulty variable or to infer corrected amounts.

**Confirmed:** the ranking page claimed a Value-for-Money index, precise percentages and fares, year-round averages and personal visits to 18 of 20 destinations. No supporting destination visit log, comparable quote sample or scoring dataset was recovered from the inspected repository/history. This review does not establish that visits never occurred; it establishes that their supporting records are unavailable here.

## Implemented corrections

The shared-content task changed 57 of the 58 affected destination articles. Paris is assigned to the separate factual-priority task and excluded from this migration, with the same withdrawal approach communicated to that task. Flight-booking, winter-sun, Greece/Turkey, UK guides and Spain satellite guides are excluded from this task.

- Replaced the repeated price table and unsupported recent-check assertion with a quote checklist. It distinguishes whole-party return travel, room/night × rooms × paid nights, person/day × people × trip days, included meals and remaining whole-party costs. It links to the calculator and planner and keeps unknown costs distinct from zero.
- Withdrew repeated daily/flight facts, unsupported weekly intro prices, duplicated price FAQs, fixed cheapest-month answers and default airline/cheapest-airport assertions. Useful visible Q&A remains.
- Removed specific unrecorded savings/price claims outside those sections on Bali, Cambodia, Dominican Republic, Krakow, Santorini, Sharm el-Sheikh, Singapore and Turkey all-inclusive. Turkey all-inclusive metadata no longer promises £350 deals or £150 savings.
- Preserved the established URLs/canonicals, images, meaningful destination paragraphs, neighbourhoods, suggested periods to compare and substantive links. Shared technical/navigation changes are handled separately.
- Rebuilt the existing `/guides/cheapest-holiday-destinations-from-uk-2026/` as an explicitly editorial shortlist. All 20 original destination relationships remain. It separates suggested three-paid-night city comparisons from seven-paid-night beach comparisons, explains country/island/city scope, offers a complete quote checklist and treats £500 as a reader's hypothetical budget cap rather than an available deal.
- Removed the ranking's ordered `ItemList` and unsupported scores, visit claim, research/average claims, deals and savings from body/metadata. Kept the established URL and existing section IDs, including legacy price-section anchors. Its displayed review date and Article modification date describe the substantive comparison-method/price-claim revision.

The 57 legacy article timestamps are not presented as a fresh destination fact-check. Their explicit status notice says remaining destination advice is not a current fare, route or entry-rule check.

## Reusable records and checks

- `data/legacy-destination-cost-review.json`: exact 58-page inventory, original cost rows, source limits, handler and evidence policy. Empty quote-record arrays mean unavailable records, not a claim that no record exists elsewhere.
- `scripts/repair_legacy_destination_costs.py`: explicit one-time, idempotent migration for the 57 shared-content pages. It does not generate prices. `--check` checks whether any migration work remains.
- `scripts/check_legacy_cost_content.py`: six focused checks covering inventory/source status, absence of withdrawn precise assertions in HTML/structured answers, explicit cost units, idempotence, destination-content preservation, non-greedy FAQ repair and the unranked shortlist's source/link/anchor integrity. The FAQ fixture deliberately contains different old accommodation (£90) and food (£17) values and verifies both are withdrawn while adjacent links and useful answers survive. Production validation never assumes accommodation and food must differ.

Validation run on 17 October 2026:

```text
python scripts/check_legacy_cost_content.py
Ran 6 tests — OK

python scripts/repair_legacy_destination_costs.py --check
Pending: 0 legacy destination pages
```

These checks inspect source and the content migration. The shared calculator's numeric calculation tests and the integrated prepared-site/browser checks belong to the wider handoff; this document does not claim those results.

## Limits and next research

This is a correction to unsupported precision, not a current-source certification of all 57 articles. Some retained destination prose still makes broad judgements about value, accommodation areas, seasonal suitability, transport or route availability. Examples include Krakow/Prague qualitative price comparisons, Turkish booking-timing advice and generic low-season/hotel-value language. Those need destination-specific source review; a withdrawal notice does not validate them. The article source dates should not be used as a research freshness signal for those remaining facts.

The ranking offers no measured cheapest destination, live deal or savings forecast. A future quantitative comparison requires contemporaneous quotes with dates, airports, trip days/paid nights, party/child ages, room, board, baggage, transfers, required extras, source references and observation time. A real visit claim requires an author/date/scope record. Do not turn the withdrawn legacy cells into presets or republish them as illustrative assumptions.

## Final bounded cleanup of three supporting pages

The final review also reproduced unrecorded research, price-ranking, fixed booking-window and guaranteed-weather assertions outside the 58-page table cohort. The following supporting pages were corrected without new prices or an invented replacement dataset:

- `/guides/cheap-all-inclusive-holidays-uk/`: withdrew claimed analysis of thousands of packages, current-data rankings, unsupported seven-night price ranges, savings percentages and fixed booking-window advice. Retained the destination relationships and replaced the price comparison with resort-inclusion checks. Package inclusions are questions to verify on the actual quote rather than universal baggage/meal/drink promises. Updated dependent metadata and visible Q&A.
- `/guides/cheapest-holidays-under-500-uk/`: uses £500 per person as a hypothetical reader cap. Removed the supposed research, guaranteed seven-night offers, “magic” timing and unsupported destination prices. Retained the destination ideas and added the scope/remainder method and links to the implemented tools. Updated title, description, social metadata and Article claims together.
- `/guides/cheapest-winter-sun-destinations-uk/`: replaced the measured-price ranking and claimed five-year tracking with editorial options; withdrew unsourced temperature ranges, fixed savings, named package prices and guaranteed heat. Retained destination links and corrected the Tenerife/Antalya comparison link to its actual article. Updated dependent metadata.
- `/guides/`: only the dependent winter-sun and £500 cards were softened to match their corrected destinations; the claim of genuine week-long flights-and-stay deals below £500 was removed.

The three articles display a scoped price/research-claim review date of 17 October 2026 and Article `dateModified` of `2026-10-17`; the root task must regenerate sitemap dates. These are not new weather, route or entry-rule fact checks. Scoped checks passed for H1/canonical/review markers, JSON-LD parsing, existing local-link targets, removed unsupported assertions and the dependent hub card. The six shared-cost checks still passed, and `git diff --check` was clean. No push or deployment was performed.
