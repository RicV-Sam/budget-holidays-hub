# Budget Holidays Hub

The primary editorial direction is now inbound UK travel under `/visit-uk/`.
The existing `/guides/` library remains available as "Holidays from the UK."
See `pivot-plan.md` for the evidence labels and field-guide publishing model.
Use `fieldwork/trip-capture-template.md` during real trips and
`templates/uk-field-guide-template.html` when turning the evidence into a page.

## Local SEO QA

Run the local crawlability and SEO audit before publishing content batches:

```powershell
python scripts/seo_audit.py
```

Or run both crawl and consistency audits:

```powershell
npm run audit:seo
```

The 17 October 2026 evidence review and local implementation handoff are in
[`docs/seo-2026-10-17/review.md`](docs/seo-2026-10-17/review.md). Run the shared
calculation, encoding, content and asset regressions before preparing a release:

```powershell
npm test
python sitemap_gen.py
npm run audit:seo
npm run prepare:pages
```

After changing the cost model or its marked static examples, run
`npm run generate:budget`. Preparation checks that the committed static examples
and blank worksheet match that model. It checks the prepared `_site` artifact
without publishing or submitting URLs.

The shared navigation and footer come from the two travel templates in
`templates/`. After updating those templates, page titles or the public route
list, rebuild the sitemap, apply the shell and regenerate the local search
index. Only sitemap pages receive the shell. Search includes individual UK
and overseas guides. The archive pages outside the sitemap stay unchanged.

```powershell
python sitemap_gen.py
npm run standardise:shell
npm run generate:search
npm run check:guides
```

Responsive WebP versions of the committed JPEG library can be regenerated
with:

```powershell
npm run optimize:images
```

To also validate YouTube embeds through oEmbed:

```powershell
python scripts/seo_audit.py --check-videos
```

The audit checks public HTML pages for titles, meta descriptions, canonicals, H1 count, missing image alt text, JSON-LD validity, broken internal links, sitemap coverage, money-page inlinks, and shared money-page nav/footer.

## Bing And IndexNow Submission

After publishing important URL changes, refresh the sitemap and dry-run search submissions. By default, both submission scripts only use sitemap URLs with recent `lastmod` values:

```powershell
npm run generate:sitemap
npm run submit:indexnow -- --dry-run
npm run submit:bing -- --dry-run
```

To submit to IndexNow, run:

```powershell
npm run submit:indexnow
```

To use the Bing Webmaster URL Submission API, set `BING_WEBMASTER_API_KEY` first, then run:

```powershell
npm run submit:bing
```

GitHub Actions also submits recently changed URLs after pushes to `main`. To enable the Bing step there, add `BING_WEBMASTER_API_KEY` as a repository secret in GitHub. IndexNow runs without a GitHub secret because the public key file is committed in the site root.

Use `--all` only for a deliberate full-sitemap resubmission:

```powershell
npm run submit:bing -- --all
npm run submit:indexnow -- --all
```
