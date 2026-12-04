# dogfoodandfun.com: Full SEO Audit

**Date:** 2026-11-17
**Scope:** Homepage, sitemap (190 URLs), sampled posts and recipes, robots.txt, llms.txt, headers
**Method:** Eight category subagents using curl and static HTML. The claude-seo Python runtime was not ready, so no browser rendering, Lighthouse, Search Console, or Google/Matomo/backlink data.

## Scores

| Category | Weight | Score | Source |
|---|---|---|---|
| Technical SEO | 22% | 82 | technical.md |
| Content Quality | 23% | 38 | content.md |
| On-Page SEO | 20% | not scored | covered in technical.md and content.md |
| Schema | 10% | 52 | schema.md |
| Performance (CWV) | 10% | 58 | performance.md (lab only) |
| AI Search Readiness | 10% | 58 | geo.md |
| Images | 5% | not scored | partly in performance.md |

**Health score: ~58/100.** Weighted over the five covered categories, renormalized to their combined 75% weight. On-page and images were not scored, so this is an estimate.

Supplementary scores: Agent readiness 68 (manual estimate), Sitemap 72, SXO 44.

## Headline issues

1. **Content trust and safety is the main problem.** Scraped recipes appear as first-hand experience. Some recipes contain unsafe amounts. Several trust claims are contradicted by the site itself. These are policy and reputation risks, not only ranking risks.
2. **Structured data is duplicated and conflicting.** Each post emits three Article entities with two different authors.
3. **Performance is limited by image weight.** Homepage images total about 3.5 MB, with no dimensions.
4. **Index hygiene.** Elementor template URLs, tag archives, and a soft-404 pagination trap.
5. **Weak SERP fit.** No named-brand review hub. Recipe and training pages don't match the page types ranking for their queries.

## What works

- All 187 non-redirecting URLs return 200 with self-canonicals.
- Security headers are in place (HSTS, nosniff, CSP upgrade, Permissions-Policy).
- AI crawlers are not blocked. llms.txt is well formed.
- Server-rendered HTML, TTFB around 44 ms, small total JavaScript.
- The methodology page and some posts have real first-party test data.

## Limits and unverified items

- **No field data.** PageSpeed Insights returned 429 and CrUX needs a key, so no LCP, INP, or CLS values exist. All performance numbers are lab estimates.
- **No Search Console.** Index status is inferred from HTTP checks, not observed.
- **No browser rendering.** Lazy-loaded content, JavaScript-injected disclosures, and the accessibility tree were not checked.
- **Sampling.** The schema agent sampled 8 pages, the content agent covered all 69 posts plus core pages, and the GEO agent sampled three posts for citability. Tag archives beyond one sample were inferred.
- **Scraped-recipe source.** The source match is inferred from title patterns and wording, not confirmed. Verify before acting.
- **SXO dog-food-reviews row** is low confidence. It only checked page 1 of the category.
- **Tooling.** `/seo setup` was not run. Fix the runtime to enable a measured re-run.

## Files

- `findings/technical.md`, `content.md`, `schema.md`, `sitemap.md`, `performance.md`, `geo.md`, `agentic.md`, `sxo.md`
- `ACTION-PLAN.md`: 30 prioritized items with dependencies
- `audit-data.json`: structured envelope for report generation
