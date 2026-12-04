# Performance / Core Web Vitals - dogfoodandfun.com (2026-11-17)

Category score: 58/100 (lab-estimate from HTML/curl inspection only; no browser run).

## Data availability
- Field data (CrUX/PSI): NOT AVAILABLE. Keyless PSI API v5 call returned HTTP 429 (daily quota exceeded). CrUX API needs a key and was not tried. No LCP/INP/CLS values are reported; none invented.
- Lab data: no Lighthouse/Chromium run. All numbers below are "lab-estimate (curl/HTML)" unless stated.
- Only the homepage was fully enumerated; the sample post was not re-fetched (user-supplied size ~149 KB).

## Measured facts (lab-estimate, curl, from a Cloudflare TLV edge)
- Homepage HTML: 143,689 B raw (matches ~144 KB); 28,806 B with brotli. Compression fine.
- TTFB 0.044s (cache hit: x-litespeed-cache hit, cf-cache-status HIT). Good (<0.8s). Single request, not a field p75.
- HTML cache-control: max-age=14400 (4h); HTTP/2, h3 advertised.
- Requests in HTML: 8 external script tags, 22 script tags total (14 inline, ~10 KB), 7 stylesheets, 10 inline style blocks (~100 KB inline CSS), 4 img tags.
- Third-party domains (5 + host): fonts.googleapis.com, fonts.gstatic.com, www.googletagmanager.com (gtag GT-TQL34LKG), cdn-reach.hostinger.com (embed.js), plus www.instagram.com / www.facebook.com (links, not loaded resources, as far as the HTML shows). 43 refs to own domain.
- Resource transfer sizes (compressed where server compresses):
  - ChatGPT-Image-Jan-10-2026-06_28_33-PM.png (FIFU "featured" image on home): 1,891,939 B (1.8 MB)
  - nalla-approved-badge.png: 1,594,067 B (1.5 MB)
  - favicon-paw-300x300.png: 80 KB; favicon-paw-150x150.png: 23 KB
  - WordPress style.min.css 17.6 KB, jquery 29.5 KB, Astra main.css 8.2 KB, Elementor frontend css 6.5 KB; all other JS/CSS < 6 KB each.
  - Total JS (external, compressed) ~ 47 KB excluding gtag (not fetched); total CSS ~ 36 KB + ~100 KB inline (raw).
- Static asset cache-control: public, max-age=604800 (7 days) on images and CSS.

## Findings

### 1. HIGH - Two multi-megabyte PNGs on the homepage (LCP / page weight)
Evidence: 1.89 MB hero-like PNG (served by FIFU from uploads/2026/01, no srcset, no width/height) and 1.59 MB badge PNG (class dff-nalla-badge, no dimensions). ~3.5 MB of the page's ~3.7 MB total image weight (lab-estimate). On a 4G mobile profile (~1.6 Mbps) that is multiple seconds of download.
Fix: re-export as WebP/AVIF at display size (target <150 KB hero, <30 KB badge); add explicit width/height; the badge is likely displayed at <300px so a 300px asset is enough. Expected impact: largest single LCP and bandwidth win.

### 2. HIGH - Likely LCP image is lazy-loaded
Evidence: the FIFU featured image tag has loading="lazy", no fetchpriority, no preload (0 rel=preload in HTML). If it is above the fold it is the LCP element and lazy-loading delays its fetch until layout. I did not verify its viewport position (no browser).
Fix: if above the fold, remove loading="lazy", add fetchpriority="high" and a <link rel=preload as=image>. Confirm with a Lighthouse "LCP element" check.

### 3. MEDIUM - CLS risk from images without dimensions
Evidence: 2 of 4 imgs have width attr (logo only, and logo is output twice, likely desktop+sticky/mobile header duplicates); both large images have no width/height.
Fix: add width/height (or CSS aspect-ratio) to FIFU image and badge. Note FIFU does not emit dimensions by default; set them in the template/theme filter.

### 4. MEDIUM - Render-blocking CSS and large inline CSS
Evidence: 7 stylesheets in head (6 local + Google Fonts), including Elementor frontend, Essential Addons, Fluent Forms widget, Hostinger Reach subscription.css, block-library (17.6 KB). ~100 KB inline <style> across 10 blocks inflates HTML (28.8 KB brotli, acceptable but uncacheable).
Fix: dequeue unused plugin CSS per page (Fluent Forms widget, Hostinger Reach subscription block, block-library if no Gutenberg blocks); LiteSpeed Cache "Critical CSS" + "Load CSS asynchronously"; trim inline CSS.

### 5. MEDIUM - Google Fonts render path
Evidence: Fraunces (3 variable styles incl. italic) + DM Sans via fonts.googleapis.com with display=swap, preconnect present for both hosts. Two extra origins, a render-blocking CSS request, and a FOUT -> CLS risk (lab-estimate; not measured).
Fix: self-host the WOFF2 subsets, preload the 1-2 above-the-fold files, drop the italic/800 weight if unused, use size-adjust fallback metrics.

### 6. MEDIUM - jQuery + jQuery Migrate + plugin JS (INP risk, low)
Evidence: jquery.min.js 29.5 KB and jquery-migrate 4.7 KB load, plus Astra, Elementor-widget, Essential Addons, Site Kit, Hostinger Reach embed.js (third-party), gtag. Total JS is small (~47 KB compressed + gtag), so INP risk is likely modest; no INP field data to confirm.
Fix: remove jquery-migrate if no legacy plugin needs it; load Hostinger Reach embed.js and gtag with defer/delay-until-interaction (LiteSpeed "Delay JS"); remove fluent-forms-elementor-widget.js on pages without forms. Verify script tag attributes (defer/async) in a browser; I did not parse them.

### 7. LOW - Favicon/site-icon files oversized
Evidence: favicon-paw-300x300.png is 80 KB (23 KB at 150px). Only fetched when referenced (apple-touch/meta icons), not blocking.
Fix: compress with oxipng/squoosh; target <15 KB.

### 8. LOW - Caching policy
Evidence: HTML max-age=14400 behind Cloudflare+LiteSpeed (cache HIT, age 5876). Static assets 7 days. Acceptable; a 1-year immutable policy on versioned assets (?ver=) would be better.
Fix: in LiteSpeed/.htaccess set max-age=31536000 immutable for versioned CSS/JS and upload images. Keep HTML TTL as is (content freshness).

### 9. INFO - Positives
- TTFB 44 ms from cache; edge cache hit; brotli on HTML; HTTP/3 available.
- Security headers present (HSTS, nosniff, referrer-policy).
- Small script payload; only one non-essential third-party tag manager (gtag) plus the Hostinger Reach widget.
- Logo uses srcset with sensible sizes.

## CWV status (no field data)
| Metric | Status | Basis |
|---|---|---|
| LCP | Unknown; at risk | lab-estimate: 1.9 MB lazy PNG, no preload |
| INP | Unknown; likely OK | lab-estimate: ~47 KB JS, jQuery only |
| CLS | Unknown; moderate risk | lab-estimate: undimensioned images, font swap |

## Priority order
1. Compress/convert the two PNGs (finding 1).
2. Un-lazy and preload the LCP image (2) and add dimensions (3).
3. Trim plugin CSS/JS, delay third-party scripts (4, 6).
4. Self-host fonts (5).
5. Re-run PSI with an API key / Lighthouse in a browser to get field + lab numbers, then re-score.
