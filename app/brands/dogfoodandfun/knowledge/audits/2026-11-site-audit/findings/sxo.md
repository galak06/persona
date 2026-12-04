# Search Experience (SXO) Findings: dogfoodandfun.com

**Category: Search Experience Optimization | SXO Gap Score: 44 / 100** (separate from the SEO Health Score)
Audit date: 2026-11-17. Method: WebFetch of 7 site pages + WebSearch SERPs for 4 head and mid-tail queries (US results).

## Headline finding (lead)

None of the three head queries has a landing page of the type Google ranks for it.

| Head query | SERP dominant type (consensus) | Best site candidate | Candidate type | Mismatch |
|---|---|---|---|---|
| dog food reviews | Review hub / brand index, plus "best X" roundups (Dogster brand A-Z hub ~100% of returned results) | none; closest is /fresh-dog-food-delivery-review-2026/ | Single first-person trial with **anonymized** brands | **CRITICAL** |
| homemade dog food recipes | Listicle roundup, "N recipes (vet-approved)" (about 70%: Hepper, Canine Bible, PureWow, A-Z Animals, JustFoodForDogs, puppyintraining) plus some single-recipe posts (~30%: thismessisours) | /recipes/ (grid of 33 cards) or /homemade-dog-food/ | Bare archive grid / single recipe | **HIGH** |
| dog training tips | Listicle, "N tips" (about 85%: AKC, Small Door Vet, Best Friends, AAHA, PetPlate, iHeartDogs, Care.com) | /category/training/ (4 posts) | Category archive; posts are niche single-command how-tos | **HIGH** |
| fresh dog food delivery review (mid-tail) | "Best fresh dog food delivery" roundups and named head-to-heads (Dogster, Hepper, masandpas "Nom Nom vs Farmer's Dog") | /fresh-dog-food-delivery-review-2026/ | Review, but services called "Service A-D" | **HIGH** |

The site is effectively not visible: a branded search ("dogfoodandfun.com Nalla") returned zero site results.

## Findings

### SXO-01 CRITICAL: No brand review pages, despite the "50+ Brands Reviewed" homepage promise
- **Evidence:** The homepage trust bar says "50+ Brands Reviewed". Food & Diet page 1 (10 posts) contains no named-brand review. The only review post anonymizes services as "Service A/B/C/D". The SERP for "dog food reviews" is a brand-indexed hub. "Fresh dog food delivery" SERPs name Ollie, The Farmer's Dog, Nom Nom and PetPlate in titles and H2s.
- **Why it matters:** Review-intent users search by brand name. Anonymized brands cannot match "[brand] review" or "X vs Y" queries and give the reader nothing to act on. The unbacked "50+" claim also undermines trust once a reader looks for the reviews.
- **Fix:** Build /dog-food-reviews/ as a hub with A-Z brand cards, rating, price/day and "Nalla-tested" flag. Publish named reviews ("Ollie Review 2026: 6 Weeks of Nalla's Data") and head-to-heads. Rewrite the fresh-delivery post with real names, an HTML comparison table and per-service scores (the 5-criteria system is described but no scores are published). Until the reviews exist, remove or substantiate "50+ Brands Reviewed". Hand off to `/seo schema` for Review/Product markup.

### SXO-02 HIGH: Recipe content is single-recipe and grid-based, but the head SERP wants a curated roundup
- **Evidence:** /recipes/ has no H1, no intro, no filters (search box only), and 33 identical "Get This Recipe" cards. The extracted text shows no card thumbnails (recheck with a rendered DOM). Top results are "9 Homemade Dog Food Recipes (Vet-Approved)" and "15 Best Homemade Dog Food Recipes: Vet-Approved & Nutritionally Complete".
- **Fix:** Create a pillar page, "Homemade Dog Food Recipes: N Nalla-Tested Meals (Balanced, With Portions by Weight)". It should list each recipe with its photo, protein, kcal/cup, time and a "complete meal vs topper/treat" label, plus a balancing section (calcium, vitamin/mineral premix) linking the existing "5 Calcium Mistakes" post. Add H1, an intro and filters (Meals / Treats / Frozen / Sensitive stomach) to /recipes/. Separate meals from treats, because 27 of the 33 are treats or biscuits.

### SXO-03 HIGH: Likely unattributed, republished third-party recipes presented as Nalla's own (trust and E-E-A-T risk)
- **Evidence:** /homemade-dog-food/ (1 lb ground turkey, 6 cups water, 2 cups brown rice, 1 tsp rosemary, "0.5 (16 ounce) package" frozen broccoli/carrot/cauliflower) matches a widely known community-recipe-site recipe word for word, including that site's quantity formatting. Sibling titles follow the same community-site naming style: "Dog Biscuits I", "Lucky and Rippy's Favorite Dog Food", "Buddy's and Bubba's Homemade Dog Food", "Sparky's Doggie Treats". 21 recipes were published on Jun 8-9 2026. The post carries the byline "Nalla's Dad", a "Nalla's verdict" section, and an image captioned "Nalla's Turkey and Veggie Stew". There is no source credit.
- **Why it matters:** A cautious owner who finds the same recipe elsewhere stops trusting the brand. This is also a copyright and helpful-content risk (scaled, unoriginal pages). The Nalla framing claims first-hand experience the page does not show.
- **Fix:** Verify the source against the recipe_db scrape log. Then either credit and link the original source with a substantively original adaptation (tested quantities, kcal, photos of Nalla's batch), or noindex/consolidate. Remove "Nalla's verdict" from any recipe that was not actually cooked.

### SXO-04 HIGH: Recipe pages fail the cautious-owner checks the SERP signals ("vet-approved", "nutritionally complete")
- **Evidence (/homemade-dog-food/):** no yield, no kcal or nutrient data, no AAFCO/balance statement. The "Portion guide" H2 gives no amounts ("small/moderate/larger"); the cup-by-weight table is buried in the FAQ. Storage is contradictory (FAQ says 3-4 days, Storage says 5 days; freezer 2-3 vs 3 months). The FAQ says "avoid seasonings" while the recipe includes rosemary. The safety line "no known canine-toxic ingredients detected" reads as automated. Several recipe cards say "vet-approved" while the footer says "not a veterinarian".
- **Fix:** Add a recipe card block at the top with yield, kcal/cup, prep and cook time, and a "Complete meal? No, needs a premix" badge. Move the portion-by-weight table into "Portion guide". Reconcile the storage numbers. Explain rosemary (or drop it). Replace the automated safety line with a human-written note. Remove "vet-approved" unless a named vet reviewed the recipe. If one did, add a reviewer byline.

### SXO-05 HIGH: Training has no "tips" listicle or beginner hub, so first-time owners land on niche protocols
- **Evidence:** The training category has 4 posts and no intro (~250 words of visible text). The posts are "Place command for remote workers", an emergency whistle recall, urban "leave it", and canicross joints. The SERP is about 85% "N dog training tips" listicles from authorities (AKC, AAHA, vets).
- **Fix:** Publish "11 Dog Training Tips I Learned Training Nalla (Beginner Guide)" as a numbered listicle. Link each tip to the deep posts (place, recall, leave it). Add a 100-word intro and a "Start here: first-week puppy plan" link to the category. Keep the engineer angle as the differentiator ("data-driven", session logs), but lead with plain-language tips.

### SXO-06 MEDIUM: Homepage has no H1, does not route by intent, and leads with off-pillar posts
- **Evidence:** No H1 tag (the banner "No hype. Just data." is not marked up). The only hero CTA is "See What Nalla Recommends" (to /blog/). Recent Posts shows 3 dental posts, not the food, recipe or training pillars. The newsletter button "Yes, Send Me Recipes!" sits under "Get Nalla's Weekly Picks", which is a mixed message. Category cards include Grooming and Lifestyle but no Recipes or Reviews card.
- **Fix:** Add an H1 such as "Dog Food Reviews, Homemade Recipes & Training, Tested on Nalla". Use 3 intent tiles (Compare dog foods / Cook for your dog / Train your dog) linking to the hubs in SXO-01, 02 and 05. Add a "Start here if you have a new dog" strip. Align the newsletter heading and button copy.

### SXO-07 MEDIUM: Thin category archives and near-duplicate recipes split ranking signals
- **Evidence:** The Food & Diet and Training archives have no intro copy. Two near-identical recipes exist: "Peanut Butter and Banana Dog Biscuits" (Jun 8) and "Peanut Butter & Banana Dog Biscuits (Nalla's Sunday Batch)" (Apr 19). There are also "Doggie Biscuits", "Dog Biscuits I" and "Best Friend Doggie Biscuits". Two slugs end in "-2" (single-ingredient-sweet-potato-chews-2, berry-yogurt-swirl-frozen-pupsicles-2), which suggests duplicate posts.
- **Fix:** Merge duplicates and 301 them to the strongest URL. Add 100-150 words of intro and "best of" links to each category archive.

### SXO-08 MEDIUM: Media depth is below the SERP norm
- **Evidence:** The review, recipe and training posts each have one featured image and no in-body photos, step photos or video. The place-command post's image path (2026/08) is later than its publish date (Mar 2026). Competing recipe and training results use step photos and video (Petfinder video result).
- **Fix:** Add 3-5 real Nalla photos per post: ingredients, the cooked batch, portioned containers, training phases. Add a 30-60 s vertical clip (reuse IG reels) on the top recipes and training posts.

### SXO-09 MEDIUM: Authority signals trail a SERP dominated by vets and institutions
- **Evidence:** The author is the anonymous "Nalla's Dad" with no credentials. Studies are cited as plain text without links (place-command post: UC Irvine, AVSAB, J Appl Anim Welf Sci). The SERP is AKC, AAHA, Small Door Vet, JustFoodForDogs, and "vet-approved" titles.
- **Fix:** Add hyperlinks to cited sources. Show a real first name and photo on /about-me/ along with a methodology summary. Consider a paid vet review of the top 5 recipes and the reviews hub. Hand off to `/seo content` for E-E-A-T depth.

### SXO-10 LOW: Internal data contradictions in the review post
- **Evidence:** Weekly price is "$17.50-$35" in the body and "$22-$35" in the FAQ. Monthly is "$70-$140" vs "$90-$140". Kibble is "$1.50-2.00/day" vs "$10-15/week". The post says "not a paid promotion" while the site carries an affiliate disclosure; that is not a contradiction, but it should be stated explicitly in the post.
- **Fix:** Use one source-of-truth price table, an "as of [date]" stamp, and an inline affiliate statement.

## User stories (derived from SERP signals)

1. **Awareness, first-time owner.** "As a new dog owner, I want a short list of training tips I can start today, so I don't build bad habits." *Signal: about 85% "N tips" listicles; Best Friends "baby steps"; PetPlate "start with basic commands".*
2. **Consideration, cautious cook.** "As an owner thinking about homemade food, I want recipes marked vet-approved or nutritionally complete, with portions, so I don't cause a deficiency." *Signal: "Vet-Approved" in 3 of the top titles; Canine Bible "most homemade recipes lack essential nutrients"; JustFoodForDogs base-mix angle.*
3. **Consideration, budget owner.** "As a budget-conscious owner, I want price per day for fresh, kibble and homemade side by side, so I know whether switching is affordable." *Signal: AI-summary emphasis on cost ("can be more OR less expensive"); "PetPlate is one of the more affordable" roundup framing.*
4. **Decision, fresh-food shopper.** "As a shopper choosing between Ollie and The Farmer's Dog, I want a named head-to-head with real trial data, so I can pick one and use the discount." *Signal: masandpas "Nom Nom vs Farmer's Dog" and "Ollie vs Farmer's Dog" ranking; "60% Off First Order" ad on the SERP.*
5. **Decision, brand checker.** "As an owner who already has a brand in mind, I want to look it up and see its rating and recall history." *Signal: the Dogster hub is organized A-Z by brand and "tracks any and all recalls".*

## Persona scoring (Relevance / Clarity / Trust / Action, 25 each)

| Persona | Page scored | R | C | T | A | Total | Weakest |
|---|---|---|---|---|---|---|---|
| Brand checker (story 5) | Homepage to Food & Diet | 5 | 10 | 8 | 4 | **27** | Action |
| Cautious owner evaluating a recipe | /homemade-dog-food/ | 15 | 12 | 6 | 12 | **45** | Trust |
| First-time dog owner | Homepage + /category/training/ | 10 | 12 | 13 | 10 | **45** | Relevance |
| Budget-conscious owner | /fresh-dog-food-delivery-review-2026/ | 18 | 11 | 12 | 7 | **48** | Action |
| Treat baker (casual) | /recipes/ | 20 | 14 | 12 | 16 | **62** | Trust |

**Improvements, weakest persona first:**
1. **Brand checker (27):** There is no brand page to land on (SXO-01). Ship the reviews hub with a brand search, a recall flag per brand and a "Check current price" CTA.
2. **Cautious recipe evaluator (45):** Trust fails on the possible republished recipe (SXO-03), contradictory storage and seasoning advice, missing kcal and yield, and "vet-approved" claims made without a vet (SXO-04). Fix the recipe card, add a balance badge, reconcile the numbers, and credit the source.
3. **First-time owner (45):** The homepage gives no "new dog" path, and the training posts assume an experienced owner ("emergency whistle recall", "canicross"). Add a "Start here" tile and the beginner tips listicle (SXO-05, SXO-06).
4. **Budget owner (48):** The cost data is good (a per-service price table and a kibble baseline), but the service names are hidden, there is no "cheapest that works" verdict, and there is no homemade cost-per-day. Add a named table, a "Best on a budget" pick, and a homemade cost-per-day row from the batch-cook post.
5. **Treat baker (62):** This is the strongest fit. Add thumbnails, meal/treat filters and per-recipe photos of Nalla.

## SXO Gap Score breakdown (site-level, representative pages)

| Dimension | Score | Evidence |
|---|---|---|
| Page Type | 4/15 | CRITICAL mismatch on reviews; HIGH on recipes and training (see table above) |
| Content Depth | 8/15 | Review and training posts are 2,000-2,600 words with FAQs (good); recipe ~700 words with no nutrition data; archives ~250 words with no intro |
| UX Signals | 7/15 | Print/PDF and FAQs present; no H1 on homepage or /recipes/; no filters; portion table buried; generic "Get This Recipe" x33 |
| Schema | 6/15 | **Unverified.** WebFetch cannot see JSON-LD; recipes show no visible prep/cook times or ratings, so Recipe rich results are unlikely. Run `/seo schema` |
| Media | 5/15 | One featured image per post; no step photos and no video |
| Authority | 6/15 | Anonymous author, "not a vet", uncited studies; SERP led by AKC, AAHA and vets; republished-recipe risk |
| Freshness | 8/10 | Posts dated Aug-Sep 2026; recipe hub unchanged since Jun 9 2026 |
| **Total** | **44/100** | |

## Priority actions
1. (CRITICAL) Build the brand reviews hub and name the services in the fresh-delivery review (SXO-01).
2. (HIGH) Audit recipe provenance before doing more SEO work on /recipes/ (SXO-03).
3. (HIGH) Build the homemade recipes pillar listicle and fix recipe cards (SXO-02, SXO-04).
4. (HIGH) Publish the beginner training tips listicle and a "Start here" path (SXO-05, SXO-06).
5. (MEDIUM) Consolidate duplicates, add archive intros, add real photos (SXO-07, SXO-08).

## Cross-skill handoffs
- `/seo schema`: verify and generate Recipe (with nutrition), Review/Product, FAQPage, HowTo-style markup.
- `/seo content`: E-E-A-T on author identity, vet review, citation links, and originality of the recipe corpus.
- `/seo page`: thin archive pages (/recipes/, category archives).

## Limitations
- The claude-seo Python runtime was not used (per instructions). render_page.py and parse_html.py did not run, so there was no rendered DOM, JSON-LD, Core Web Vitals or above-the-fold screenshot. Page data comes from WebFetch's text extraction, which may miss lazy-loaded images, recipe card thumbnails and structured data.
- SERP data comes from the WebSearch tool (US), not a live Google SERP. SERP features (PAA, featured snippet, AI Overview layout, ads) could not be observed directly; only an ad-like result and summary emphasis were visible. The "dog food reviews" query returned only 2 results (both Dogster), so consensus confidence for that query is low.
- No ranking, impression or click data (GSC not accessed). Persona scores are analyst judgments, not user testing.
- The SXO-03 recipe-provenance match rests on recipe text and naming patterns. Confirm it against the scrape log before acting.
