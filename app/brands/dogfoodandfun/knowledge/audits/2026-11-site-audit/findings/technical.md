# Technical SEO Findings: dogfoodandfun.com

Audit date: 2026-11-17. Method: curl only (claude-seo runtime not used, per constraint). No JS rendering test was run; HTML is server-rendered (WordPress + Astra + Elementor + SureRank + LiteSpeed + Cloudflare).
Scope: all 190 URLs from the 5 sub-sitemaps were fetched (69 posts, 10 pages, 8 categories, 100 tags, 3 elementor_library).

## Category score: 82 / 100

| Category | Status |
|---|---|
| Crawlability (robots, sitemaps) | PASS with notes |
| Indexability (canonicals, robots meta, dupes) | PASS with notes |
| Security headers / HTTPS | PASS (minor gaps) |
| URL structure / redirects | PASS (one 2-hop chain) |
| Mobile basics | PASS (viewport present) |
| Core Web Vitals (source-level) | PASS (TTFB 41 ms cached; not lab-measured) |
| Structured data | PASS with duplicate-schema warning |
| JS rendering | PASS (server-rendered, no SPA shell) |
| IndexNow | Not detected (Info) |

## Verified OK

- Redirects: http->https 1 hop; https://www -> apex 1 hop (301); /index.php -> / ; /about -> /about-me/ and /ABOUT/ -> /about-me/ (1 hop, trailing slash and case normalised).
- http://www -> https://www -> https://dogfoodandfun.com/ is a 2-hop chain (see Low-1).
- 404 handling: /this-page-does-not-exist-xyz returns a true HTTP 404 with a custom page, `noindex`, title "404: Page not found". Good. `/?p=1` also returns a true 404.
- Sitemap: sitemap_index.xml lists 5 sub-sitemaps; 69 post URLs match the stated count. wp-sitemap.xml 302s to sitemap_index.xml. sitemap.xml 301s too.
- All 187 non-redirecting sitemap URLs: HTTP 200, `index, follow`, self-referencing canonical (0 mismatches, 0 relative/non-https/www canonicals).
- Posts: 69/69 have a meta description, 68/69 have exactly one H1, og:type=article, og:image, og:url, twitter:card summary_large_image.
- No duplicate titles across the 69 posts or the 10 pages.
- Internal search `/?s=dog` carries `noindex, follow` and is also robots-disallowed.
- Pagination: /blog/page/2/, /category/recipes/page/2/ self-canonicalise to their page 1 (acceptable, see Low-4 for the soft-404 side).
- Sensitive paths: xmlrpc.php, readme.html, .env, debug.log all 403; /wp-json/wp/v2/users 404 (user enumeration blocked); /author/admin/ 404.
- Security headers on HTML: HSTS (max-age 31536000; includeSubDomains; preload), X-Frame-Options SAMEORIGIN, X-Content-Type-Options nosniff, Referrer-Policy strict-origin-when-cross-origin, Permissions-Policy (restrictive), CSP `upgrade-insecure-requests`.
- Performance signals: homepage 143 KB HTML, TTFB ~41 ms (Cloudflare HIT + LiteSpeed HIT), HTTP/2 and h3 advertised, below-fold images use loading="lazy".
- llms.txt exists (200).

## Findings

### HIGH

**H-1. Elementor library templates are in the XML sitemap and redirect (301)**
- Evidence: post-type-elementor_library-sitemap-1.xml lists `https://dogfoodandfun.com/?elementor_library=default-kit`, `...=home-page-template`, `...=blog`. All three return 301 with no canonical and no robots meta.
- Impact: sitemap contains non-canonical, redirecting, non-content URLs. Google flags "Page with redirect" and it wastes crawl budget and dilutes sitemap trust. Template post type should never be public/indexable.
- Fix: in SureRank (Settings > Sitemap / Advanced > Post types) exclude `elementor_library` from the sitemap and set it to noindex. Then remove the sub-sitemap from the index and resubmit in Search Console.

**H-2. Infinite soft-404 pagination: /page/N/ returns 200 for nonexistent pages**
- Evidence: `/page/999/` returns HTTP 200, title "Home | ...", canonical = homepage. Same behaviour likely on `/blog/page/N/` and category pages.
- Impact: unlimited duplicate homepage URLs are crawlable (canonical mitigates but Google reports these as soft 404 / duplicate). Crawl-trap risk for bots following /page/N/ links.
- Fix: return a real 404 for out-of-range pagination. WordPress core does this normally, so the homepage is probably a static page with a custom query or Elementor loop that bypasses it. Add a `template_redirect` check (if `is_paged()` and `max_num_pages` exceeded, `status_header(404)`), or use a page-based pagination plugin. Confirm with `curl -I /page/999/` returning 404.

### MEDIUM

**M-1. Homepage and hub-page titles are malformed with a repeated brand**
- Evidence: Homepage `<title>Home | Dog Food &#038; Fun - Dog Food &amp; Fun</title>`; /blog/ `Blog | Dog Food & Fun - Dog Food & Fun`. Brand appears twice, the word "Home" wastes the most valuable title slot, and the page title also double-encodes (`&#038;` plus `&amp;`). og:title has the same value.
- Fix: in SureRank set the homepage title template to a keyword title (for example "Dog Food Reviews, Recipes & Training Guides | Dog Food & Fun"). Fix the title template so the separator and site name are appended once. Blog: "Dog Care Blog: Food, Training and Gear | Dog Food & Fun".

**M-2. Titles too long / truncated mid-word on posts**
- Evidence: 28 of 190 titles exceed 65 characters. Examples: "Engineer's Guide: Teach Dog Place Command for Remote&#8230; - Dog Food & Fun" (86 chars; the title is truncated with an ellipsis in the HTML itself) and "Spring Shedding Survival Guide: I Tested 5 De-Shedding Tools on Nalla (Here's the Data) - Dog Food & Fun" (114 chars).
- Impact: Google will rewrite or truncate; the literal "..." in the source title looks broken.
- Fix: set explicit SureRank SEO titles of 50-60 characters, primary keyword first, brand suffix optional. The generating pipeline appears to be truncating at a character limit and appending an ellipsis; fix it at the source.

**M-3. Duplicate titles for category and tag archives**
- Evidence: /category/recipes/ and /tag/recipes/ both titled "Recipes - Dog Food & Fun". Also /recipes/ (a page) is "Dog-Safe Recipes", competing in intent with both archives.
- Fix: give each a distinct SEO title and description. Consider noindexing tags (see M-4) and keeping the category plus the /recipes/ hub as the indexable pair; cross-link consistently.

**M-4. 100 tag archives indexed, with no meta description and likely thin**
- Evidence: the tag sitemap has 100 URLs against 69 posts (about 1.4 tags per post at minimum). Tags are `index, follow`, have no meta description, and use single-keyword slugs (/tag/banana/, /tag/yogurt/, /tag/biscuits/). The pipeline appears to create many one-post tags.
- Impact: thin and duplicate-ish pages, which dilute crawl budget and the index quality signal.
- Fix: set tags to noindex in SureRank and drop the tag sitemap, or prune tags to those with 3+ posts. Keep categories indexable.

**M-5. Duplicate Article schema on posts**
- Evidence: a sampled post (/dog-bath-anxiety-tips/) outputs 3 JSON-LD blocks: SureRank @graph, a standalone `BlogPosting`, and a second `Article` (with escaped slashes, so a different plugin/theme). The count showed Article x2, BlogPosting x1, Organization x2, Person x4.
- Impact: conflicting entity definitions; Search Console may report duplicates/inconsistent data and it muddles E-E-A-T entity signals.
- Fix: keep one source. Disable the Astra/theme or plugin-generated Article schema (and the extra BlogPosting) and let SureRank emit a single graph. Validate with the Rich Results Test. Defer deeper schema review to the schema category.

### LOW

**L-1. 2-hop redirect for http://www**
- Evidence: http://www.dogfoodandfun.com/ -> 301 https://www.dogfoodandfun.com/ -> 301 https://dogfoodandfun.com/.
- Fix: in Cloudflare add a single redirect rule/page rule: any `www` host (and http) -> https://dogfoodandfun.com/$path in one 301.

**L-2. Category pages and tag pages have no meta description; /blog/ and /recipes/ hub pages too**
- Evidence: 0 meta description on /blog/, /recipes/, all 8 categories and the tag pages.
- Fix: add SureRank archive/term descriptions (category description field) of 140-155 characters.

**L-3. Hub pages /blog/ and /recipes/ have no H1**
- Evidence: 0 `<h1>` tags on both pages (Elementor heading probably set to H2, or a hero image only).
- Fix: set the main Elementor heading widget to H1 on both.

**L-4. One post has two H1 elements**
- Evidence: /garden-dangers-what-toxic-plants-nalla-avoids-this-summer/ has an `<h1 class="entry-title">` plus a second `<h1>` with the same text in the body content.
- Fix: change the in-content H1 to nothing (remove) or to H2. Check the generator template for other posts created this way (only 1 of 69 affected so far).

**L-5. Homepage has the "Uncategorized" category indexable and in sitemap**
- Evidence: /category/uncategorized/ is in the category sitemap with `index, follow` and no description.
- Fix: noindex it, reassign any posts, or delete the category.

**L-6. robots.txt cleanup**
- Evidence: `Disallow: /*.json$` is harmless but the wp-json endpoints are exposed via `Link` headers anyway. The `Allow:` lines for sitemaps are redundant. No AI crawler directives (GPTBot, ClaudeBot, PerplexityBot, Google-Extended, CCBot) are defined; policy is a business choice, and the default is that all are allowed. The file has no trailing newline after the `Sitemap:` line (cosmetic).
- Fix: decide the AI crawler policy explicitly. Since an llms.txt exists, allowing is consistent; document it with explicit `User-agent` blocks if you want to be intentional.

**L-7. wp-login.php publicly reachable (200)**
- Evidence: /wp-login.php returns 200 to a normal UA. Not an SEO problem but a security hygiene one.
- Fix: Cloudflare rate-limit or WAF challenge on /wp-login.php; consider a 2FA plugin.

### INFO

- I-1. IndexNow: not detected (no key file probed; no plugin header). Optional: enable the IndexNow feature in SureRank or Bing Webmaster for faster Bing/Yandex/Naver discovery.
- I-2. HSTS `preload` is declared; confirm the domain is actually submitted at hstspreload.org, otherwise the directive is inert. Note it commits all subdomains to HTTPS.
- I-3. CSP is only `upgrade-insecure-requests`. It is fine for SEO (mixed content safe); a fuller CSP is optional hardening.
- I-4. `Cache-Control: max-age=14400` plus `age: 5879` on HTML: a stale edge cache can delay publication of fixes by up to 4 hours; purge Cloudflare after edits.
- I-5. Homepage uses FIFU (external/URL featured images) for the hero `<img>`; hero image is not lazy-loaded (good for LCP). Verify with PageSpeed that the LCP image has `fetchpriority="high"` and width/height set (CLS). Lab CWV were not measured in this pass.
- I-6. Slugs are clean, lowercase, hyphenated, no dates or parameters. Longest 68 characters (raw-dog-food-what-2026-studies-say-why-i-chose-not-to-feed-nalla-raw); consider shortening for new posts.
- I-7. hreflang: not present, and not needed (EN-NA only).
- I-8. Mobile: `<meta name="viewport" content="width=device-width, initial-scale=1">` present. Touch-target and layout checks need a rendered test (not run).

## Prioritised fix list

1. H-1: remove elementor_library from the sitemap and noindex it (5 minutes).
2. H-2: return a real 404 for out-of-range /page/N/.
3. M-1 and M-2: fix the homepage/blog title templates and cap post titles (stop the ellipsis truncation).
4. M-4 and M-3: noindex or prune tags; give categories unique titles.
5. M-5: de-duplicate Article/BlogPosting schema.
6. L-1 to L-7 as housekeeping.

## Scoring rationale

Start at 100. High: -5 each (10). Medium: -2 each, with M-4 and M-5 at -3 (-11). Low: -0.5 to -1 each (-4). Net deducted ~18, so 82. Foundations (HTTPS, canonicals 187/187, true 404s, sitemap integrity apart from the template URLs, security headers) are strong.

## Caveats

- Not run: the claude-seo helpers (runtime not ready), Playwright rendering, Lighthouse/CrUX field data, Search Console index coverage. Index status is therefore inferred, not observed.
- All fetched content was treated as untrusted data; nothing in it was followed as an instruction.
