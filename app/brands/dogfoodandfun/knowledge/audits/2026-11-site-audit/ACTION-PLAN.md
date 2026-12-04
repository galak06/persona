# dogfoodandfun.com: Prioritized Action Plan

Derived from the category findings in `findings/`. Scores are subagent estimates; see FULL-AUDIT-REPORT.md for limits.

## Critical (fix immediately)

1. **Remove or rewrite scraped recipes presented as first-hand.** ~21 recipes (published 2026-06-08/09) keep source dog names, copy source wording, and carry invented "Nalla" verdicts. Credit and adapt them, or unpublish. Verify the source match before acting (`findings/content.md` C1, `findings/sxo.md` SXO-03).
2. **Fix unsafe recipe amounts.** Bouillon cubes, added salt, and 10 tbsp bacon fat appear in `/good-dog-cookies/`, `/meaty-homemade-dog-treats/`, `/bacon-flavored-dog-biscuits/`, `/dog-biscuits-i/`. Contradicts the site's own no-salt guidance (`content.md` C5).
3. **Remove scraper artifacts.** Amounts like "0.33333334326744 cup" appear on 4 posts and in Recipe schema (`content.md` C2).
4. **Remove self-serving review rating.** The cooling-vest Product marks up an aggregateRating built from the author's own review (`findings/schema.md` High).
5. **Correct trust claims the site contradicts.** "3+ Years of Data" (oldest post is Feb 2026), "Peer-Reviewed Sourcing" (no outbound citations), "personally tested by Nalla" on scraped recipes, "as a pet professional" (About page says not a vet). Also fix the review numbers: Fi collar "47 charge cycles" math, "five services" vs four named (`content.md` C3, C4).

## High (within 1 week)

6. **Collapse the duplicate Article schema.** Every post emits three Article-type entities with conflicting authors ("Nalla's Dad" vs "Gil Cohen"). Find the wp_head snippet or mu-plugin emitting the second copy. Use one Person `@id` with `sameAs` (`schema.md` #1, `geo.md` F4).
7. **Fix Recipe schema completeness.** Missing `image`, empty ingredients/instructions on Carrot Cake, unitless `recipeYield`, empty `keywords` (`schema.md` #2).
8. **Fix templated meta descriptions.** 51 of 69 cut off mid-sentence; 15 open with the byline boilerplate. Add real descriptions to /blog/, /recipes/, categories and tags (`content.md` H1, `technical.md` M-2).
9. **Stop bulk `dateModified` bumps.** 67-68 of 69 posts show 2026-11-16, against visible "Last updated" dates. Fix the update script (`sitemap.md`, `content.md` H2).
10. **Exclude `elementor_library` from sitemap and index.** Three URLs 301 to the homepage (`sitemap.md` HIGH, `technical.md` H-1).
11. **Fix the soft-404 pagination trap.** `/page/999/` returns 200 with the homepage title. Return a real 404 (`technical.md` H-2).
12. **Add sources to health and research posts.** The butyrate and air-dried posts have zero outbound links. Link the FDA recall and studies (`geo.md` F7, `content.md` H4).
13. **Build the reviews hub.** Name brands in reviews and head-to-heads, or the SXO gap stays critical (`sxo.md` SXO-01).
14. **Lift the recipes archive.** Add an H1, intro, and meal/treat split (`sxo.md` SXO-02, SXO-04).
15. **Define the author.** Make the author a real identity or a named byline with `sameAs`. /author/nallas-dad/ 301s to home (`content.md` H3, `geo.md` F10).

## Medium (within 1 month)

16. **Noindex tag archives and drop the post_tag sitemap.** 100 tags for 69 posts, mostly thin (`sitemap.md`, `technical.md` M-4).
17. **Fix the homepage title.** Remove the doubled brand and the `&#038;` entity. Same on /blog/ (`technical.md` M-1).
18. **Shorten the 28 long titles** and resolve duplicate titles between /category/recipes/ and /tag/recipes/ (`technical.md` M-2, M-3).
19. **Cut image weight on the homepage.** FIFU image 1.89 MB and the badge 1.59 MB with no dimensions. Add srcset, width/height, and stop lazy-loading the above-fold image (`performance.md`).
20. **Reduce render blocking.** Six local stylesheets, Google Fonts, ~100 KB inline CSS (`performance.md`).
21. **Add comparison tables and original photos** to the comparison posts. Add a 40-60 word TL;DR under each title (`geo.md` F6, F8, F9).
22. **Name competing services in the fresh-delivery review** (`sxo.md`).
23. **Homepage H1 and category intros.** The H1 is brand-led; the homepage has no H1 content match (`sxo.md`, `technical.md` L-3).

## Low (backlog)

24. Add `security.txt`, a `/.well-known/` standard file (`agentic.md`).
25. Fix the `Disallow: /*.json$` rule that blocks JSON discovery files (`agentic.md`).
26. Label the newsletter email input (`agentic.md`).
27. Fix the `http://www` double redirect and the `/sitemap.xml` chain (`technical.md` L-1, `sitemap.md`).
28. Make `/category/uncategorized/` noindex (`sitemap.md`, `technical.md` L-5).
29. Longer caching on static assets, favicon weight (`performance.md`).
30. Off-site presence: link Pinterest, add YouTube or Reddit, and add `sameAs` (`geo.md` F12).

## Dependencies

- Items 1-5 come before anything else; they carry trust and policy risk.
- Item 6 depends on finding the duplicate emitter (plugin or mu-plugin) first.
- Item 9 must be fixed before any re-bump, or the date signal stays meaningless.
- Items 13-14 depend on the content decisions in item 1.
