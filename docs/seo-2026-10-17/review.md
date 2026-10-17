# SEO implementation review — 17 October 2026

Initial implementation snapshot, prepared before release authority. At that point nothing was committed, pushed, deployed or submitted for indexing. The subsequent authorised review and release gate are recorded in [release-review.md](release-review.md).

Repository: `https://github.com/RicV-Sam/budget-holidays-hub.git`
Branch: `codex/seo-evidence-2026-10-17`
Worktree: `C:/Users/ricca/Desktop/budget-holidays-hub-seo-review`
Baseline: `fc9064cd94a78b70ba36ec73cf878ea2047c2246`, matching fetched `origin/main`.
Deployment source: `.github/workflows/pages.yml`, preparing `_site` and publishing `gh-pages` for `budgetholidayshub.com`. The original main checkout was preserved.

The attached audit and implementation prompt were treated as evidence and a proposed worklist under the user's local implementation request. Their publication suggestions did not grant release authority.

## What changed and why

**Batch A — confirmed repairs implemented.** The repeated accommodation/food values exist in static HTML; their original source mapping could not be recovered. All 58 affected tables, dependent price claims and repeated research assertions were corrected by withdrawing unsupported amounts, keeping destination advice and providing explicit quote units. No replacement market prices were invented. The ranking now describes an editorial shortlist with separate city-break and beach-week comparisons.

Paris transport/museum rules, flight-booking advice, winter climate claims and current Land's End parking were checked against current official sources. Historical visit dates and photographs remain distinct from current tariff checks. London bus advice states both today's fare and the announced 1 November effective date. See [source records](factual-sources.md), [claim dependencies](../../data/travel-claims.json) and [shared-content scope](shared-content.md).

Six Article image references now use relevant existing visible country images; each replacement also returned HTTP 200 from the current live asset URL. Sixty-two misleading return links now lead to `/guides/`. Arbitrary nearby lists were removed or replaced with parent, alternative and practical next-step links. Encoding repair covers 15 source pages: the audit's cases plus an additional Malta defect. The homepage scrollbar-width defect, nested shortlist image overflow and narrow legacy cost-table wrapping were corrected at the responsible elements.

Greece/Turkey now includes exactly one incumbent analytics loader/configuration. Browser runtime loaded it, but observed collection included **Google Ads**, with no GA4 collection request observed. This establishes source/runtime parity, **not GA4 receipt or a repaired account configuration**. No tag destination, consent configuration or account setting was changed. See [runtime evidence](analytics-runtime.json).

**Batch B — useful products and four priority pages implemented.** The calculator and planner now use one calculation module for interactive output and generated static examples. Users can enter their own GBP quotes, distinguish days/nights and rooms/people, record child ages, keep missing costs unknown, avoid counting package inclusions twice and choose contingency. Outputs show party totals and equal shares. The planner compares two appropriately matched budgets, separates time from money, and provides real print and CSV workflows. No inputs are stored in URLs, sent by the tool to a server, or retained after reload.

The correct UK example remains £748 per sharing adult, £1,108 solo and £860.20 with 15% contingency. Greece/Turkey gained a scoped local-fee example and specific hotel-listing checks; no matched holiday quotes were fabricated. The destination shortlist and Land's End retain their URLs and useful evidence. Hub cards now describe those actual deliverables. Contact's unsupported London research-team claim was reconciled with the existing UK-based author record. See [tool implementation](tools.md).

**Batch C — local cluster/maintenance work implemented, research and external outcomes incomplete.** Spain family, June, September and place-shortlist pages retain distinct jobs and URLs, with complete-cost workflows and useful links. They no longer claim unsupported price rankings, booking windows or seasonal savings. This is not a new month-specific climate/calendar/hotel-operations study. The already reviewed main Spain article remains intact.

The current sitemap still contains exactly 118 URLs. All 52 archive sources remain unchanged after line-ending normalization. The prepared artifact has 171 HTML routes: 118 indexable pages, 52 intentional archive pages and one existing retired Spain alias. The older source audit additionally counts three unpublished templates; its 174/56 counts are not the deployment footprint. Live negative controls still returned real 404s. No new redirect, noindex or URL migration was introduced.

Typed claim and relationship records, affected-price provenance, an issue ledger, model/static parity checks and deployment-artifact checks now support future maintenance. Google currently confirms [FAQ rich-result retirement](https://developers.google.com/search/updates) and [no special llms.txt requirement](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide); no speculative AI markup was added. Account-level AI reporting/settings were not inspected.

**Batch D — held for evidence.** No new destination × airport × month pages were generated. Original field evidence, real matched quotes or another distinct useful evidence unit must precede expansion.

## Validation and review evidence

- All 58 supplied evidence-file checksums verified. The offline reproduction script reconciled the supplied main-host exports: **5 clicks / 4,269 impressions**, 17 September–14 October, versus **11 / 5,577** in the preceding 28 days. Nature is separate; sparse query rows and unreconciled country/device cuts are not full-audience evidence. See [saved baseline](verified-search-baseline.json) and the original [input archive](input/Budget_Holidays_Hub_SEO_Evidence_2026-10-17.zip).
- `npm test`: 12 model tests, six encoding/formatting/artifact-inventory tests and six shared-content regressions; additionally, all 118 pages pass the targeted asset/analytics/fragment/archive checks.
- `npm run audit:seo`: crawl/canonical/sitemap/content consistency checks. The existing crawler's ignore rule was corrected to allow an explicitly selected `_site` root while still ignoring nested generated directories; the prepared artifact is also audited directly.
- `npm run prepare:pages`: static model/example/CSV parity, clean public artifact, then the same evidence checks against `_site`.
- Responsive browser checks and screenshots: see [viewport matrix](browser-matrix.json). Initial browser review caught and corrected shortlist images and a narrow table; final recorded widths have no page-wide overflow. Basic keyboard skip/control order, error focus, no-JavaScript example, real CSV download and two-quote interactions were exercised. [Tool flow](tool-flow.json) and [settled 200% text result](analytics-zoom.json) record details.
- [All 171 prepared routes](prepared-route-checks.json) returned 200; [six replacement image URLs](replacement-images-http.json) returned 200. Archive hashes and source noindex/canonical protections are checked separately from HTTP success.
- Local mobile Lighthouse reports completed and contain metrics, but processes exited 1 during Windows temporary-profile cleanup. These concurrent diagnostics preceded the final responsive cleanup, are **not final-build performance acceptance**, and provide no field INP/Core Web Vitals claim. A separate browser launch for a cleaner rerun was blocked by execution policy with no more specific reason supplied. See [diagnostic record](performance-summary.json).

These checks do not prove WCAG conformance, live deployment, Google recrawl/indexing, conversion, revenue or traffic improvement. The final command receipt is in [validation.json](validation.json).

## Review files and remaining work

[Issue ledger](issue-ledger.json) maps BHH-01–20 to observed evidence, cause, status and validation. [Changed-file map](changed-file-map.json) lists source paths, affected page URLs and finding IDs. [Proposed PR description](pr-description.md) is ready to reuse.

The first follow-up is GA4 destination/event receipt verification and production mobile performance measurement after an approved release. Then collect contemporaneous matched Greece/Turkey quotes and the Spain satellite pages' original date/operating evidence. Some retained legacy qualitative destination/route advice still needs individual source review; a withdrawal notice is not a certification of those claims. Backlink, full Page Indexing, Manual Actions and AI-report conclusions remain unverified.

After an approved deployment, record its actual date and compare fixed main-host priority-page cohorts over 28 complete post-release days, extending to 56–84 days if the sample remains sparse. Keep query suppression, host scope, seasonal differences and GA4 receipt separate. No monitoring automation was created.

## Release and rollback

Run the commands above and verify sitemap regeneration produces no further difference before release. Pushing `main` triggers the existing deployment and search-submission workflows; that action requires the separate publication decision requested by the user. Review local changes here first.

If this batch is approved and later released, rollback can revert its reviewed commit(s), rerun the same checks and redeploy through the existing workflow. No production rollback or setting change was needed in this task.
