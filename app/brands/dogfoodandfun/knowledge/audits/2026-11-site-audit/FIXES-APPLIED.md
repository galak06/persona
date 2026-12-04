# dogfoodandfun.com — Fixes Applied (2026-11-17)

All changes made through the WordPress REST API as `claude_user`. Every write was backed up first to `backup/`. Nothing was deleted: problem content was set to **draft**, settings were changed in place, new media was **added** next to the original.

Final origin check (cache-busted): **14/14 passed**. Visitors see changes once the Cloudflare HTML cache (4 h) expires or is purged — **Caching → Configuration → Purge Everything**.

## Changes

| # | Fix | How | Backup / rollback |
|---|-----|-----|-------------------|
| 1 | Duplicate Article schema ("Gil Cohen", 404 logo) | Removed the Article block from Code Snippet 11 (Recipe block kept) | `snippet-11-original.json` — restore its `code` |
| 2 | Recipe schema author | Snippet 11 author `Gil Cohen` → `Nalla's Dad` (matches visible byline) | `snippet-11-before-author.json` |
| 3 | Elementor removed | Privacy page edit-flag cleared; 2 unused templates trashed; plugin deactivated | `privacy-policy-2407-original.json`, `elementor-template-*.json`; reactivate plugin, untrash in WP |
| 4 | Duplicate privacy heading | Removed content `<h2>Privacy Policy</h2>` (theme prints the H1) | `privacy-policy-2407-original.json` |
| 5 | Home title doubled brand | SureRank page 2101 title → `%site_name% - %tagline%` | `surerank-home-2101-original.json` |
| 6 | `/page/N/` soft-404 trap | New Code Snippet 30 returns 404 for paginated *pages* | Deactivate snippet 30 |
| 7 | Self-serving review rating | Removed `aggregateRating` from cooling-vest post 2945 (Review kept) | `post-2945-cooling-vest-original.json` |
| 8 | 174 tag archives indexed | SureRank global `no_index` += `post_tag`; tag sitemap dropped automatically | `surerank-global-settings-original.json` (side effect: SureRank trimmed a stray space in the Organization URL — an audit finding) |
| 9 | **20 recipes copied from allrecipes.com** (confirmed by `recipe_db.source_url`; includes all 4 unsafe-amount and all "0.3333 cup" posts) | Set to **draft** + Redirection 301 → `/recipes/`. Search Console: 0 clicks since June 8 | `backup/scraped-posts/post-*.json`; set status `publish`, delete redirects in group 1 |
| 10 | Contradicted trust claims | Home "50+ Brands Reviewed" → "Data-First Reviews"; "Every product… on this site is personally tested" → "Products… I review are tested"; About "Peer-Reviewed Sourcing" → "Research-Led Sourcing"; cooling vest "as a pet professional" → "as an engineer"; home meta + social "no affiliate bias" → "affiliate links clearly disclosed" | `backup/trust-claims/` |
| 11 | 32 cut-off meta descriptions (`%content%`) | Set to each post's own WP excerpt, trimmed to whole sentences ≤155; social (og/twitter) descriptions set to match | `backup/meta-descriptions/`, `backup/social-descriptions/`; list in `meta-descriptions-applied.json` |
| 12 | 1.59 MB homepage badge (shown at 120 px) | New 240 px copy (63 KB, media 5306), width/height added | Original file untouched; `page-2101-before-badge.json` |
| 14 | 5 recipe images hotlinked from hcti.io (carrot cake, pumpkin soup, sweet potato fries, turkey meatballs, grilled salmon) | Downloaded, converted to JPEG (~265–290 KB each), uploaded as new media; post content repointed via REST; featured image + FIFU repointed with FIFU's own `fifu_dev_set_image()` in a single-use Code Snippet (id 32, auto-deactivated) because FIFU reverts REST writes. 0 hcti.io references left site-wide | `backup/hcti-selfhost/` (post JSON, `applied.json`, snippet PHP). Unused leftover: media 5309 (first PNG upload of the carrot cake, 1.1 MB) |
| 13 | 10 of 13 `/recipes/` cards showed the paw placeholder | Snippet 25 took images from in-content JSON-LD, then FIFU meta — both empty for these posts. Added a featured-image fallback in the repo source (`persona/app/brands/dogfoodandfun/wordpress-snippets/dff-recipe-index.php`) and deployed with `scripts/deploy_recipe_index.py` (lint + live verify). 13/13 cards now have images | Script backup `persona/app/brands/dogfoodandfun/backups/recipes_page/3314-20261117T200657Z.json`; `--rollback <backup>` |

## Needs your decision

1. ~~Amazon affiliate links removed on 2026-11-16 (229 links, 48 posts)~~ — **resolved: owner confirmed the Amazon links are not relevant.** This also explains the audit's "bulk dateModified" finding: those were real content changes, not a re-save bug.
2. **Recipe-card PDFs of the drafted recipes** (`/wp-content/uploads/2026/06/recipe-card-*.pdf`) are static files, still public and indexed; drafting the post doesn't hide them. Options: Cloudflare rule (`X-Robots-Tag: noindex` or 410 on those paths) or delete the media items.
3. **Drafted recipes in the recipe DB** still carry `wp_url`; any pipeline step that "updates by wp_url" will edit drafts (harmless) — none will republish them.

## Follow-ups (not done)

- **Blog-card images** on the homepage (0.6–0.8 MB each) come from FIFU full-size URLs inside a shortcode; needs the card renderer to use smaller images.
- **~13 older excerpts open with a story hook** rather than a summary — fine as descriptions, better rewritten.
- **SureRank still emits 2 Article-type nodes per post** (graph Article + BlogPosting). Lower priority than the removed conflicting copy.
- **Source citations** in research/health posts (audit: "Peer-Reviewed Sourcing" was reworded rather than backed with links).
- **13 probe-looking subscriber accounts** (e.g. `testtest-comandsleep5`, `markerprobexssexample-com`, registered in batches on 2026-07-20 and 2026-09-09) — subscriber role only; likely a security scan. Four administrator accounts exist (`nallas-dad`, the Gmail account, `claude_user`, `claude_desktop`).
- **og:image is a 1.89 MB PNG** (social previews only; not loaded by visitors).
