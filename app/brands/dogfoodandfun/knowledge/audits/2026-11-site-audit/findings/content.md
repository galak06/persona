# Content Quality: dogfoodandfun.com

Audit date: 2026-11-17. Method: raw `curl` fetch (no JS render) of 6 core pages, the author archive, and **all 69 posts** in `post-type-post-sitemap-1.xml`. Main content was extracted with a local stdlib parser. Readability uses Flesch Reading Ease (FRE). The claude-seo Python runtime was not used, so `metadata_template.py` was not run. The templated-metadata check below compares strings by hand.

## Scores

| Metric | Score |
|---|---|
| **Content Quality (category)** | **38 / 100** |
| E-E-A-T composite (weighted) | 32 / 100 |
| AI citation readiness | 45 / 100 |

| E-E-A-T factor | Weight* | Score | Basis |
|---|---|---|---|
| Experience | 20% | 40 | The site has a lot of first-person narrative. But 21 recipes are scraped community recipes with made-up "Nalla's verdict" blocks, and several review numbers contradict themselves. |
| Expertise | 25% | 35 | The author is a pseudonym ("Nalla's Dad") with no credentials and no vet review on YMYL nutrition and health posts. The /methodology/ page is strong. |
| Authoritativeness | 25% | 25 | Posts have almost no outbound citations, there is no `sameAs`, and the author archive 301-redirects to the homepage. |
| Trustworthiness | 30% | 30 | The site has disclosure, methodology, disclaimer and contact pages. Against that: several trust claims are provably false, statistics have no source, and some recipes conflict with the site's own safety advice. |

*Internal scoring model, not Google weights.

### Sample (word count / FRE)

| URL | Words | FRE | Notes |
|---|---|---|---|
| / | 476 | 47 | Below the 500-word homepage floor. Meta says "no affiliate bias". |
| /blog/ | 1,537 (cards) | 54 | No H1, no meta description |
| /recipes/ | 1,095 (cards) | 40 | No H1, no meta description |
| /about-me/ | 471 | 44 | Meta description is a scraped fragment ("What I'm Not 🐶 Meet the Co-Founder...") |
| /methodology/ | 594 | 51 | Best trust page on the site |
| /affiliate-disclosure/ | 346 | 27 | Hard to read. Makes claims the posts don't meet (see C3). |
| /fresh-dog-food-delivery-review-2026/ | 2,508 | 54 | Anonymised "Service A-D". Statistics have no source. |
| /fi-collar-vs-tractive-3-month-test-2026/ | 1,718 | 52 | Charge-cycle numbers don't add up |
| /dog-food-recall-2026-what-to-stop-feeding-now/ | 2,149 | 53 | YMYL. Cites the FDA without linking to it. |
| /dog-cooling-vest-review-engineer/ | 1,272 | 49 | Calls the author "a pet professional" |
| /why-carousels-beat-reels-for-dog-content-in-2026/ | 1,702 | 52 | Off-topic for readers (Instagram strategy) |
| /dog-biscuits-i/ | 735 | 59 | Scraped recipe, raw float quantities |
| /sparkys-doggie-treats/ | 767 | 55 | Scraped recipe, raw float quantities |
| /peanut-butter-and-banana-dog-biscuits/ | 761 | 54 | Overlaps with /peanut-butter-banana-dog-biscuits-nallas-sunday-batch/ |
| /dog-safe-carrot-cake-recipe/ | 418 | 46 | Thin. No FAQ, no portion guide. |

Site-wide readability is fine (posts mostly FRE 45-62, plain-English level). Readability is not the problem. Authenticity and trust are.

---

## Critical

### C1. 21 scraped third-party recipes are presented as the author's own first-hand experience
- **Evidence:** 21 posts were published on 2026-06-08 and 2026-06-09. Their titles keep other people's dog names: /sparkys-doggie-treats/, /bries-banana-and-honey-dog-treats/, /buddys-and-bubbas-homemade-dog-food/, /lucky-and-rippys-favorite-dog-food/, /dog-biscuits-i/.
- 17 posts use the source's "350 degrees F (175 degrees C)" style instructions word for word. Examples: /dog-biscuits-i/, /good-dog-cookies/, /poochie-meat-cakes/, /pup-cakes/.
- Every one is wrapped in an invented first-person intro and verdict: "Nalla goes absolutely wild" (10 posts), "last weekend" (11 posts), and on /sparkys-doggie-treats/ "Nalla absolutely adores these treats!"
- **Why it matters:** The September 2025 QRG treats copied or lightly reworded content with no original value, and invented experience claims, as Lowest-quality signals. That is worse for a site whose whole pitch is "Nalla-tested". The same content is also published on the original source sites, so these pages duplicate external content.
- **Fix:** For each of the 21 posts, either (a) actually make the recipe and rewrite it with your own measurements, photos, changes and an honest verdict, or (b) noindex or remove it. Drop the source dog names from titles and slugs (set up 301 redirects). Never auto-generate "verdict" text. That is the one section that has to be real.

### C2. Raw float quantities leaked from the scraper
- **Evidence:** "0.33333334326744 cup bacon grease" (/dog-biscuits-i/). The same artifact appears on /sparkys-doggie-treats/, /peanut-butter-and-banana-dog-biscuits/ and one more post (4 total). Many other posts show "0.5 cup" or "1.5 pounds" where a cook would write fractions.
- **Why it matters:** This is visible proof of machine-generated, unedited content on a page that claims hand testing. It also flows into Recipe schema `recipeIngredient`, which feeds rich results and AI answers.
- **Fix:** In the publisher pipeline, format quantities as fractions (1/3, 1/2) before rendering. Republish the affected posts. Add a check that blocks publishing if any quantity has more than 2 decimal places.

### C3. Trust claims the site itself contradicts
| Claim | Where | Contradiction |
|---|---|---|
| "no fluff, no affiliate bias" | Homepage meta description | Affiliate-monetised site. Unprovable "no bias" claims read as marketing. |
| "Every product, food, and gadget on this site is personally tested by Nalla" | Homepage | C1 (scraped recipes). The fresh-food review names no product at all. |
| "3+ Years of Data" / "50+ Brands Tested" | /about-me/, homepage | The oldest post is 2026-02-15. No post lists 50 brands. |
| "Peer-Reviewed Sourcing. Veterinary research only." | /about-me/ | 0 outbound citations on 4 of 5 sampled reviews. Only /dog-cooling-vest-review-engineer/ links anywhere (akc.org homepage). |
| "as a pet professional" | /dog-cooling-vest-review-engineer/ | /about-me/ says "Not a veterinarian or certified pet nutritionist". |
| "Posts that contain affiliate links include an Affiliate Disclosure notice near the top" | /affiliate-disclosure/ | No disclosure text in the sampled posts' body. The "gear" blocks also currently have no links at all (see L2). |
| "I publish the math for a 25-lb adult dog" | /methodology/ | The fresh-food review uses "a 30 lb dog" instead. |
| Living situation | Posts | "whole apartment" (/peanut-butter-banana-dog-biscuits-nallas-sunday-batch/), "Our Apartment Into a Fur Factory" (spring shedding) vs "our backyard fence" and "suburban zoomies" (/fi-collar-vs-tractive-3-month-test-2026/) |
- **Fix:** Rewrite badges and statistics to match what can be checked (for example "Testing since 2026", "N products reviewed" counted from the site). Remove "pet professional". Either add a real top-of-post disclosure or change the disclosure page. Stick to one 25-lb reference dog. Keep personal details consistent, and maintain them in `nalla_facts.md` so generated drafts don't invent them.

### C4. Review numbers look fabricated (YMYL product reviews)
- **Evidence (/fi-collar-vs-tractive-3-month-test-2026/):** "I logged 47 full charge cycles for the Fi collar" alongside "Fi collar lasted 14 days between charges" over about 90 days. That works out to about 6 cycles, not 47. Tractive "112" cycles at every 3 days works out to about 30.
- **Evidence (/fresh-dog-food-delivery-review-2026/):** It opens with "Five fresh dog food services", then "I shortlisted 4 major services". The brands are anonymised as "Service A-D", so the review can't be checked. "73% of dog owners say..." and "61% say they don't trust" have no source.
- **Evidence (/why-carousels-beat-reels-for-dog-content-in-2026/):** "78% of dog owners we surveyed in our community" with no survey described.
- **Why it matters:** Google's reviews system and the QRG want evidence of real testing: named products, photos, measurements. Numbers that contradict themselves are a strong low-quality and possibly deceptive signal, and AI engines that cite them pass the error on.
- **Fix:** Name the products in every review. Replace invented statistics with real logs, a screenshot or table of the raw data, or remove them. Cite a source (with a link) for every market statistic. Add a pre-publish step that checks numbers for consistency.

### C5. Recipes conflict with the site's own dog-safety guidance (YMYL)
- **Evidence:** /good-dog-cookies/ uses "2 cubes beef bouillon cube". /meaty-homemade-dog-treats/ uses bouillon plus added salt. /bacon-flavored-dog-biscuits/ uses "1 teaspoon salt" and "10 tablespoons bacon fat". /dog-biscuits-i/ uses bouillon plus bacon grease and says the bouillon question is handled ("this recipe accounts for that").
- Meanwhile /chicken-bone-broth-for-dogs/ says salt is "Absolutely NOT in this recipe". Most commercial bouillon cubes contain onion or garlic powder and a lot of sodium. Nalla is described as having a "sensitive stomach", yet she "went wild" for high-fat bacon-grease biscuits.
- **Fix:** Remove or reformulate the bouillon, salt and bacon-fat recipes (for example, swap in low-sodium broth with no onion or garlic). Make the "Safety note" specific to each recipe instead of generic. Treat high fat as a pancreatitis risk in the safety gate.

## High

### H1. Templated metadata across the site (manual heuristic check)
- **Evidence:** 15 of 69 post descriptions begin with the same stock text: "By Nalla's Dad / August 17, 2026 We only recommend gear we actually us..." (examples: /human-grade-dog-food-worth-it-in-2026/, /batch-cook-dog-food-like-a-pro-2026-guide/, /air-dried-vs-freeze-dried-dog-food-2026-guide/). 51 of 69 descriptions end mid-sentence because they are the first ~160 characters of the body.
- Other descriptions start with section labels ("The Hook: Why I Spent 3 Months..."). The /about-me/ description is a run of headings. /blog/ and /recipes/ have no meta description.
- Titles also double the brand ("Home | Dog Food & Fun - Dog Food & Fun") or end with a stray dash ("Dog Cooling Vest Review - Dog Food & Fun -").
- **Assessment:** site_risk is high. Roughly 22% of descriptions share the same byline-plus-disclaimer opening, and 74% are truncated excerpts. The repeated closing phrase "We only recommend gear we actually use" (in the body of 68 of 69 posts) is the repeated text that most clearly marks bulk generation.
- **Fix:** Write a unique 140-155 character description for each post that summarises its finding. Stop the byline and disclosure from appearing first in the excerpt (move them out of the first paragraph or set a manual excerpt). Fix the title template so the brand appears once.

### H2. Mass `dateModified` updates without matching content changes
- **Evidence:** 68 of 69 posts show `dateModified` 2026-11-16 or 2026-11-17 in schema. The visible text says "Last updated: August 14, 2026" (for example /fresh-dog-food-delivery-review-2026/). The 15 posts above carry byline dates that differ from `datePublished` (for example a byline of Aug 17 vs published 2026-08-20).
- **Why it matters:** Bumping freshness dates without changing the content is a known low-quality signal. The mismatch between schema and visible date also undercuts the /methodology/ promise about "last updated" dates.
- **Fix:** Change `dateModified` only when the body really changes. Keep the visible "Last updated" date and the schema date the same. Make bulk scripts (such as affiliate-block updates) leave `post_modified` alone.

### H3. Weak author entity
- **Evidence:** `Person` schema is `"name":"Nalla's Dad"` (givenName "Nalla's", familyName "Dad") with no `sameAs`. Its `url` /author/nallas-dad/ 301-redirects to the homepage. Nothing shows a real name, photo or professional profile.
- **Fix:** Bring back a real author archive page with a bio. Add `sameAs` links (Instagram, Facebook, Pinterest, and LinkedIn or GitHub to support the "engineer" claim). Consider a first name and a photo. A pseudonym can work, but the persona then needs verifiable footprints.

### H4. YMYL health posts have no citations and no expert review
- **Evidence:** /dog-food-recall-2026-what-to-stop-feeding-now/ names 3 recalls and says "according to the FDA" but has no link to fda.gov. Posts such as /grain-free-dcm-taurine-truth/, /raw-dog-food-what-2026-studies-say-why-i-chose-not-to-feed-nalla-raw/, /dog-gut-microbiome-butyrate-what-the-research-says-2026/ and /diabetic-dog-treats/ make health claims. In the sample, only /methodology/ links to fda.gov.
- **Fix:** Link primary sources inline (FDA recall notices with lot numbers, PubMed or DOI links, AAFCO). Add a "Sources" list per post. For health posts, get a veterinarian or DVM review and show "Reviewed by" with credentials. /diabetic-dog-treats/ ("dogs who need a little extra care with their blood sugar") needs a vet caveat or should be removed.

## Medium

### M1. Off-topic content
- /why-carousels-beat-reels-for-dog-content-in-2026/ is Instagram creator strategy written for marketers, not dog owners. It thins out the site's topical focus.
- **Fix:** Noindex it or move it off the site.

### M2. Recipes cannibalising each other
- /peanut-butter-and-banana-dog-biscuits/ vs /peanut-butter-banana-dog-biscuits-nallas-sunday-batch/ (same dish).
- Three bone-broth posts: /chicken-bone-broth-for-dogs/, /homemade-bone-broth-for-dogs-safe-no-bone-recipe-2026/, /gut-supportive-bone-broth-turmeric-gelatin-squares/.
- Many interchangeable "dog biscuit" posts (/doggie-biscuits/, /best-friend-doggie-biscuits/, /dog-biscuits-i/).
- /berry-yogurt-swirl-frozen-pupsicles-2/ and /single-ingredient-sweet-potato-chews-2/ keep "-2" slugs. The base slugs redirect to them.
- **Fix:** Merge the PB-banana pair, keeping the "Sunday batch" version (it has the stronger first-hand detail). Make each bone-broth post serve a different search intent. Clean up the -2 slugs.

### M3. Thin recipe pages
- The five "dog-safe-*" recipes run 343-425 words (for example /dog-safe-sweet-potato-fries-recipe/ at 343). They have no FAQ, no portion guide, and no storage section, unlike the later template.
- **Fix:** Bring them up to the full recipe template: portion by weight, storage, a specific safety note, and a real photo.

### M4. Hub pages are below the topical-coverage floor
- The homepage has 476 words (floor 500).
- /blog/ and /recipes/ have no H1 and no intro copy, only post cards.
- **Fix:** Add an H1 and 100-200 words of intro to each hub. Group recipes by type (treats, meals, frozen) with short explanations.

### M5. Repeated AI-style phrasing
- Repeated phrases include "went absolutely wild", "game-changer" (6 posts), and "As an engineer" (7). Many posts use the same "The Hook: / The Problem: / The Verdict:" headings, which read like a prompt scaffold left in the text (/fi-collar-vs-tractive-3-month-test-2026/, /why-carousels-beat-reels-for-dog-content-in-2026/).
- **Fix:** Remove the scaffold labels from H2s. Add a list of banned phrases to the LLM prompt (SKILL.md) and an automated check for repeated n-grams before publishing.

## Low

### L1. /affiliate-disclosure/ is hard to read
- FRE is 27 (the site average is about 50).
- **Fix:** Use shorter sentences.

### L2. "Gear I Actually Use" blocks are boilerplate with no links
- The identical gear blocks (same product blurbs) appear on 21+ posts. In the fetched HTML the products are `<strong>` text with no `href`.
- **Fix:** Either restore the affiliate links with `rel="sponsored"` plus a top-of-post disclosure, or vary the blocks per recipe. As they stand they are duplicate text with no value to the reader.

### L3. Email address is Cloudflare-obfuscated
- On /methodology/ and /affiliate-disclosure/ the address renders as "[email protected]" without JavaScript.
- **Fix:** Fine for users. Make sure /contact-us-dog-nutrition/ also shows a working form.

## Info (strengths to keep)
- /methodology/ is a strong trust asset. It includes a cost-per-day formula, says "sample size of one — it's not science", and has a "How to push back" section. Link it from every review.
- /about-me/ has clear "What I'm Not" disclaimers (not a vet or nutritionist).
- The best posts have real first-hand detail and data: /peanut-butter-banana-dog-biscuits-nallas-sunday-batch/ (gram weights, xylitol-free note, an honest anecdote) and the Fi collar escape-alert test design. This is the voice to scale, without the invented numbers.
- Most posts have question-style H3 FAQs plus FAQPage, Recipe and Review schema. The structure is good for AI extraction.

---

## AI citation readiness (45/100)
- **Plus:** question-based H3s with direct answers, FAQ blocks on about 50 of 69 posts, Recipe schema, a clear H2 hierarchy, and a methodology page.
- **Minus:** statistics with no source (73%, 61%, 78%), numbers that contradict themselves (C4), no outbound sources, anonymised products ("Service C"), a weak author entity (H3), and float-garbage ingredient amounts in Recipe schema (C2). AI engines prefer to cite named, sourced, consistent facts. At the moment the most quotable numbers are also the least reliable.
- **Fix order:** C4, then H4 (sources), then H3 (author entity). Then add a two-to-three-sentence "Key finding" summary box at the top of each review, with named products and real numbers.

## Structured findings (audit-data.json, Content Quality)
```json
{"category":"Content Quality","score":38,"eeat":{"experience":40,"expertise":35,"authoritativeness":25,"trustworthiness":30,"composite":32},"ai_citation_readiness":45,
"findings":[
{"id":"C1","severity":"Critical","title":"21 scraped community recipes framed as first-hand Nalla experience","urls":["/sparkys-doggie-treats/","/dog-biscuits-i/","/bries-banana-and-honey-dog-treats/"]},
{"id":"C2","severity":"Critical","title":"Float artifacts (0.33333334326744 cup) in recipe ingredients and schema","count":4},
{"id":"C3","severity":"Critical","title":"Trust claims contradicted by site content (3+ years, every product tested, pet professional, disclosure placement)"},
{"id":"C4","severity":"Critical","title":"Self-contradicting review numbers and unsourced statistics","urls":["/fi-collar-vs-tractive-3-month-test-2026/","/fresh-dog-food-delivery-review-2026/"]},
{"id":"C5","severity":"Critical","title":"Recipes with bouillon/salt/bacon fat contradict site safety guidance (YMYL)","urls":["/good-dog-cookies/","/meaty-homemade-dog-treats/","/bacon-flavored-dog-biscuits/","/dog-biscuits-i/"]},
{"id":"H1","severity":"High","title":"Templated metadata: 15/69 descriptions share byline+disclaimer opener; 51/69 truncated excerpts","site_risk":"high","shared_cta_phrases":["We only recommend gear we actually use"]},
{"id":"H2","severity":"High","title":"68/69 posts dateModified bulk-bumped to 2026-11-16/17; visible dates disagree"},
{"id":"H3","severity":"High","title":"Pseudonymous author, no sameAs, author archive 301s to homepage"},
{"id":"H4","severity":"High","title":"YMYL health/recall posts lack outbound citations and vet review"},
{"id":"M1","severity":"Medium","title":"Off-topic Instagram-strategy post"},
{"id":"M2","severity":"Medium","title":"Recipe cannibalisation and -2 slugs"},
{"id":"M3","severity":"Medium","title":"Thin dog-safe-* recipes (343-425 words)"},
{"id":"M4","severity":"Medium","title":"Hub pages lack H1/intro; homepage 476 words"},
{"id":"M5","severity":"Medium","title":"Repetitive AI phrasing and prompt-scaffold H2s"},
{"id":"L1","severity":"Low","title":"Affiliate disclosure FRE 27"},
{"id":"L2","severity":"Low","title":"Boilerplate unlinked gear blocks on 21+ posts"},
{"id":"L3","severity":"Low","title":"Cloudflare-obfuscated email without JS"}]}
```
