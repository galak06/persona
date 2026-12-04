# Sitemap audit: dogfoodandfun.com (2026-11-17)

Method: curl + python3 stdlib only. All 5 child sitemaps fetched and parsed; every URL in the page, post, category and elementor_library sitemaps (plus 99 tag URLs) status-checked, with meta robots read.

## Category score: 72/100

## Summary table
| Check | Result |
|---|---|
| Index + 5 children parse as valid XML | PASS (all HTTP 200) |
| robots.txt Sitemap line | PASS (`Sitemap: https://dogfoodandfun.com/sitemap_index.xml`, absolute, 200) |
| Size limits | PASS (max 100 URLs/file) |
| priority/changefreq | PASS (absent) |
| lastmod valid W3C | PASS |
| lastmod accuracy | WARN (post sitemap, see F2) |
| 404 / redirect / noindex URLs | FAIL (3 elementor_library URLs, see F1) |
| Published content missing from sitemap | PASS (see F5) |
| Thin archives in sitemap | WARN (see F3, F4) |

Counts: elementor_library 3, page 10, post 69 (the 69 matches the brief), category 8, post_tag 100 (one file, may be capped), total about 190.

## Findings

### F1 [HIGH] elementor_library sitemap lists 3 non-indexable URLs
Evidence:
- `/post-type-elementor_library-sitemap-1.xml` lists `/?elementor_library=default-kit`, `=home-page-template` and `=blog`.
- Each returns 301 to `https://dogfoodandfun.com/`. These are Elementor templates, not public pages.
- Result: redirected URLs in the sitemap, plus duplicate-home canonicalization noise.
- (A 404 and noindex reading from my first pass came from a harness bug where lines were concatenated without newlines. Re-check showed `?elementor_library=blog` is a 301 as well.)
Fix: in the SEO plugin, set Templates (elementor_library) to "Show in search results: No". That removes it from the sitemap and adds noindex. Drop the elementor_library child sitemap from the index.

### F2 [MEDIUM] Post lastmod is bulk-touched and not trustworthy
Evidence:
- 67 of 69 posts have lastmod 2026-11-16, with timestamps 09:02:31 to 09:03:21, i.e. a single bulk update (script or bulk save) 50 seconds long.
- Only 1 post differs (2026-09-07) and 1 is 2026-11-17.
- This covers old scraped-style recipes (e.g. /birthday-bones/, /dog-biscuits-i/) and 2026 articles alike, so it does not reflect real content change.
- Categories (8) and tags (100) all share one lastmod, 2026-11-13T08:57:10.
- Index-level lastmod is "now" (2026-11-17T18:42) for every child, so it is regenerated at request time.
Impact: Google learns to ignore lastmod on the site, which loses freshness signals for the genuinely updated posts.
Fix:
- Stop the automation that re-saves all posts (or make it only update `post_modified` when content actually changes).
- Do not mass re-save.
- Taxonomy lastmod should follow the newest post in the term.

### F3 [MEDIUM] post_tag sitemap: 100 tag archives, likely thin
Evidence:
- 100 tag URLs, all 200 and `index, follow`.
- Sample `/tag/dog-shedding/` shows about 1 post (the same Spring Shedding guide).
- Tags such as `furminator`, `banana`, `oats` and `fiber` are single-ingredient or keyword tags with 1 to 2 posts each.
- 69 posts against 100 tags means roughly 1.4 tags per post, so almost every tag is a near-duplicate of a single post.
- The 100 count may also be a cap by the plugin; there may be more tags not listed.
Recommendation: yes, remove post_tag from the sitemap and set tags to noindex,follow. Keep it that way unless a tag has at least 5 substantive posts. Alternatively prune the tags to those with 3 or more posts.
Not verified: the exact per-tag post counts (I only sampled 1 tag archive).

### F4 [LOW] Category sitemap includes "uncategorized"
Evidence: `/category/uncategorized/` is listed. 8 categories overall; the `recipes`, `dental-care` etc. archives are fine.
Fix: remove or noindex Uncategorized (reassign posts to a real category). Keep the other 7 categories.

### F5 [PASS] Coverage: no published posts or pages missing
Evidence:
- Crawled /blog/ and /recipes/ pages 1 to 8, extracting same-host links.
- Every post/page permalink found (88 same-host links, minus category/tag/asset links) is present in the post or page sitemaps. Zero missing.
- Pages sitemap covers /, /blog/, /recipes/, /methodology/, /about-me/, /contact-us-dog-nutrition/, legal pages.
- All 69 posts + 10 pages + 8 categories returned 200 with `index, follow`.
Caveat: /blog/page/N and /recipes/page/N returned 200 for N=1..8 (probably the same or fallback content), so pagination depth is not a reliable completeness proof. The crawl is a link-list comparison only. Drafts or private posts are not checkable externally.

### F6 [LOW] Sitemap URL variants and redirects
Evidence:
- `/sitemap.xml` returns 301 to `/wp-sitemap.xml`, which returns 302 (to the real index).
- robots.txt has `Allow: /wp-sitemap.xml`, but the real index is /sitemap_index.xml. Two competing sitemap entry points exist, and the core WP sitemap may be enabled in parallel.
- The 302 on wp-sitemap is a temporary redirect; the chain is two hops.
- `/post-type-post-sitemap-2.xml` returns 200 (a valid empty urlset, not a 404). Harmless, but non-existent children should 404.
Fix:
- Keep a single canonical sitemap.
- Point `/sitemap.xml` straight to `/sitemap_index.xml` with a 301.
- Remove the `/wp-sitemap.xml` Allow line.
- Submit only `sitemap_index.xml` in Search Console.

### F7 [INFO] robots.txt notes
- `Disallow: /*.json$` is fine.
- Sitemap line is correct, absolute and reachable.
- Blocks /search/ and /?s=, which is good.
- It does not block `/?elementor_library=`; handle through noindex (F1).
- There is an XSL stylesheet (`sitemap-stylesheet.xsl`) on the sitemaps; harmless.

### F8 [INFO] Content-quality gate (doorway/programmatic)
Not a location-page site (0 location pages), so the 30/50 threshold gates do not apply. Note the recipe posts are near-duplicate in structure (dog-safe-*-recipe series), which is a content-category concern, not a sitemap one.

## Priority fixes
1. Remove elementor_library from the sitemap and noindex it (F1).
2. Stop the bulk re-save so lastmod becomes meaningful (F2).
3. Noindex tags and drop post_tag from the sitemap (F3).
4. Cleanup: Uncategorized and sitemap.xml redirect chain (F4, F6).

## Not checked
- Search Console sitemap status and indexed counts.
- Draft and private posts.
- Image sitemap entries (`image:` tags present on page, post and template URLs; not validated).
- Per-tag post counts beyond one sample.
