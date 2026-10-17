# Batch B — planning tools (BHH-10 / BHH-11)

Implementation date: 17 October 2026. Local review only; this work did not commit, push, submit indexing requests or deploy.

## Findings validated against main

- `/calculator/` had eight hardcoded outbound destination presets while metadata claimed 20+. Its airfare, hotel and daily spending were multiplied by a travel-style multiplier. It used nights for daily spending, had no room-sharing/party model and produced unsupported conditional saving recommendations. The initial HTML also contained the reported hidden 20% saving claim.
- `/planner/` promised a downloadable cost worksheet, a booking-window guide and a comparison matrix. Its primary action linked to `/guides/`; there was no worksheet file or quote-comparison implementation. The monthly inflation/flight-frequency and personally verified booking-date claims were unsupported in the inspected implementation.
- The existing UK seven-day worked example was arithmetically correct: £748 per sharing adult, £1,108 solo, and £860.20 per sharing adult with 15% contingency. Those values and the international-flight exclusion were preserved.

These attached-document findings were treated as review leads, then checked against source. The calculator and planner were improved in place; no new indexable page routes were created.

## Changes

- `assets/js/budget-model.js` is a dependency-free GBP model shared by the interactive UI and static HTML generator. It handles paid nights independently of trip days, room-night prices, per-person daily food/transport, whole-party quotes, children and recorded ages, and optional contingency. No age-based discount or airfare multiplier is applied.
- Each cost is explicitly priced, unknown, included elsewhere or outside scope. Unknown is never treated as a complete £0 price. Included items require a note identifying the covering quote, and at least one covering priced line must exist; they are not added twice. Output distinguishes the known subtotal, contingency, missing costs, exclusions, party total and rounded equal share per traveller.
- The calculator starts with unknown prices. Users can load the labelled UK ground-budget illustration, enter their own amounts, reset the quote, print the worksheet/results or export the completed quote as CSV. The UK article has the same editable example, with international flights, bags and required extras initially outside its ground-budget scope.
- The planner now contains two real quote editors and a comparison. It refuses a saving/difference result when dates/routes are missing or do not match, terms have not been recorded, the confirmation checkbox is unchecked, there are unknown costs, or the trip/party/ages/scope/category coverage/contingency differ. The displayed difference describes user-entered budgets, not an observed offer or guaranteed saving. Travel time is separate and is not assigned a monetary value.
- A real blank CSV worksheet is available at `/assets/downloads/holiday-budget-worksheet.csv`; an HTML worksheet and UK worked example remain useful without JavaScript. Print controls use the browser's print dialog. A completed export identifies unknown/excluded costs rather than filling their numeric columns with zero. Spreadsheet formula-like user text is escaped.
- Tool inputs remain in page memory. There is no tool request, URL state, local-storage persistence, API key, external quote lookup or new analytics event. Export uses a local browser Blob. Existing GA configuration and canonical URLs are preserved.
- Unsupported averages, booking-window, inflation, personal-verification and saving claims were removed from these two tool pages and their metadata/JSON-LD. No new market-price claims were introduced.

## Maintenance

Run `node scripts/build-budget-tools.mjs` after changing shared cost definitions, controls or example assumptions. It regenerates only marked tool/example/worksheet sections in the three owned HTML pages and the blank CSV.

Run `node scripts/build-budget-tools.mjs --check` for a read-only parity check. The generator imports the same `calculateBudget` and `ukExample` functions used for interactive output. Existing UK narrative examples outside the generated region should be rechecked if its assumptions change.

## Verification completed by implementation agent

- `node --check assets/js/budget-model.js` and `node --check assets/js/budget-tools.js`: passed.
- `node --test tests/budget-model.test.mjs`: 12 tests passed, 0 failed. The tests cover UK sharing/solo/contingency totals; distinct room/meal values; days versus nights; room counts; adults/children without discounts; true zero versus unknown; included-package deduplication and missing covering price; zero-night trips; invalid inputs; comparable/incomparable quote boundaries including room counts; money versus time; CSV escaping; static-generation parity; preserved canonicals and one GA config per owned page.
- The static generation parity test is read-only and checks all three owned HTML pages plus the CSV.

The parent agent is responsible for final deployment-artifact and browser verification, including mobile/desktop, keyboard, print and export behaviour. Do not infer those checks from the model tests; see the consolidated validation handoff for their actual results.

## Limitations and intentional boundaries

- This is a planning worksheet, not a live quote engine or fare eligibility checker. Travellers must check final prices, room capacity, child rules, visas/ETA, insurance and provider terms themselves.
- Per-person values are an equal arithmetic split, not individual adult/child fares. Party totals are calculated in integer pence; equal shares round at display time and can differ by pennies when summed.
- A single room-night rate represents the whole stay. The interface explains how to enter a weighted room-night rate and record split-stay details. It does not generate individual night-by-night booking lines.
- Changing dates or travellers does not automatically reprice a whole-party quote. The UI explicitly asks users to replace those entered quote amounts for the new trip. Loading the UK illustration always restores its stated two-adult assumptions; the static solo example is calculated separately with its correct one-adult party allowances.
- A single daily food/local-transport rate applies equally to every traveller. Different actual rates need a recorded weighted daily average or a separately calculated whole-party allowance in the appropriate party-total line; no discount is inferred from age.
- Dates and route matching use case-insensitive text equality; this conservative comparison can require users to standardise wording. The manual checkbox records the user's assessment of room/board/baggage/transfer/cancellation equivalence. The tool cannot independently authenticate their quotes.
- Printable static worksheets and the blank CSV work without JavaScript. Editing/calculating/exporting completed quotes require JavaScript. Reset/reload discards in-memory entries; users should export a CSV before leaving if they want to keep them. There is no CSV re-import.
- No organic traffic improvement is claimed from this local implementation. Search impact requires a separately approved release and subsequent measurement.
