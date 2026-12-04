# Dog Food & Fun — Media Channel Audit
*Nalla's Dad | 2026-04-14 | prioritized action list*

## TL;DR — state of the stack

| Channel | Status | Biggest problem |
|---|---|---|
| Website | Live, 18 posts, solid positioning | Duplicate-slug cannibalization, thin homepage proof, weak internal linking |
| Facebook | Live at numeric ID `61586923685573`, 1 post visible, 0 reviews | Site's JSON-LD points to wrong URL (`/dogfoodandfun`) — broken `sameAs`, entity split |
| Instagram | @dogfoodandfun, 25 posts, **6 followers**, following 25 | Follower/following inversion, bio typo, no reels, weak cross-link |

Positioning is strong ("engineer-led, data-driven, no fluff"). Execution and distribution are the gap, not the brand.

---

## P0 — Fix this week (quick wins, high impact)

**1. Fix the Facebook `sameAs` URL + claim a vanity handle.** The FB page is live at `facebook.com/profile.php?id=61586923685573` (page name: "Dog Food and Fun", category: Animals & Pets). But your site's JSON-LD points to `facebook.com/dogfoodandfun`, which 404s. Two fixes, both required:
   - **Immediate:** update the `sameAs` in the Organization schema + every social icon on the site to the numeric-ID URL.
   - **This week:** set a Page username (`@dogfoodandfun` if available, or `@nallasdad`) in Page Settings → Username. Then update schema/icons a second time to the clean vanity URL. Meta requires 25 likes for some Page usernames — boost a post with $5 in your target geo to cross the threshold fast.

**2. Kill duplicate-slug cannibalization.** The sitemap shows:
- `/dog-safe-carrot-cake-recipe/` **and** `/dog-safe-carrot-cake-recipe-2/`
- `/dog-gps-tracker-comparison-2/` (implies a sibling `/dog-gps-tracker-comparison/`)

Pick the stronger URL, 301 the loser, canonicalize. WordPress + SureRank makes this a 5-minute fix. These dupes are actively splitting link equity.

**3. Fix the Instagram bio typo.** Current: "Read blog our https://dogfoodandfun..." → change to "Read the blog → dogfoodandfun.com". First impression + link-in-bio is your only clickable asset on IG.

**4. Lock the IG "link in bio" strategy.** You have one link slot. Point it to a simple `/start-here/` hub page (or use Linktree), not the homepage. Hub page = 4 featured posts (one per pillar) + newsletter CTA.

---

## P1 — Next 2 weeks (structural, compounding returns)

**5. Homepage proof & above-the-fold hook.** "Better Food, Better Fun, Better Life" is generic. Replace with a specific, differentiated hook, e.g., *"Dog food reviews written like spec sheets. No affiliate fluff."* Add a 2-line credibility bar: "18 reviews · Ingredient-forensics methodology · Nalla-tested."

**6. Internal linking pass.** 18 posts, no visible cross-linking strategy on the homepage. Add a "Related reviews" block to every post (pillar → pillar), and a "Start Here" section on the homepage that routes new visitors into your best 3 evergreen pieces (label-reading guide, DCM/taurine post, cost-per-serving post).

**7. Instagram content reset — reels, not photos.** 25 posts, 6 followers means the format isn't working. Switch to reels for 80% of output:

| Format | Cadence | Example |
|---|---|---|
| Reel: "Label forensics in 30s" | 2×/week | Hold up a bag, circle the red flags |
| Reel: "Nalla tests X" | 1×/week | Durability test in timelapse |
| Carousel: Cost-per-serving chart | 1×/week | Repurpose blog data as swipeable infographic |
| Story: Behind-the-scenes | Daily M–F | Nalla eating, unboxings, label photos |

Hashtags: mix of `#dogfood` `#dognutrition` (big, low-rank) with `#dogfoodreview` `#kibblereview` `#dogmom` `#dogdadlife` (mid-tier, reachable). Avoid banned/broken tags — check monthly.

**8. Facebook: run it as a mirror, not a primary.** Page is live but near-empty (1 post in 20h, 0 reviews). FB organic reach for a new pet page is brutal, so don't spend creative effort there. Instead:
- Auto-cross-post IG reels + every new blog post via Zapier/Make (or Meta Business Suite's native IG→FB link).
- Enable "Reviews" on the page and ask early newsletter subscribers for one.
- Turn on Messenger auto-reply with a link to your `/start-here/` hub.
- Reserve $20–50/month for boosted posts targeting Israel + English-speaking dog-owner interest stacks. FB ads are still cheap for top-of-funnel pet content.

Avoid the middle ground (sporadic manual posting) — worst ROI.

---

## P2 — 30–60 days (content & SEO foundation)

**9. Keyword clustering around your moat.** Your differentiator is *analytical / engineer-led*. Few competitors own these clusters — claim them:

| Cluster | Target | Example article |
|---|---|---|
| Cost-per-serving | "cheapest high-protein dog food 2026" | Already have `smart-dog-food-costs`; spin into a 10-brand comparison table |
| Ingredient forensics | "ingredients to avoid in dog food" | Missing — top-of-funnel winner |
| Data-driven training | "how long to train recall" | Build on `emergency-recall-whistle-protocol` |
| DCM/taurine | Already have `grain-free-dcm-taurine-truth` | Add a calculator widget — backlink magnet |

**10. Add structured data to reviews.** You have the Organization schema. Add `Review` / `Product` schema to every food/gear post for rich results (star ratings in SERPs). SureRank supports this natively.

**11. Email: actually do something with the list.** You capture emails but the homepage gives no hint of what subscribers get. Promise and deliver: *"Monthly: one new review, one recall alert, one Nalla update."* Send it. Even a 50-person list beats 6 IG followers for conversion.

**12. Content calendar — 3 posts/week, steady.** Batch to protect your weekends:

| Day | Channel | Asset |
|---|---|---|
| Mon | Blog | New review or deep-dive (long-form) |
| Mon | IG reel + FB mirror | Trailer for Monday's post |
| Wed | IG reel | Quick tip / myth-bust |
| Thu | Newsletter | Monthly edition (one per month) |
| Sat | IG carousel + FB mirror | Weekly "Nalla ate this" data recap |

---

## P3 — Strategic bets (quarterly)

**13. Trending angles to ride in 2026.**
- **Fresh/gently-cooked vs. kibble cost analysis** — huge search interest, nobody publishes honest math.
- **Raw feeding safety with data** — polarized niche, engineer voice cuts through.
- **GLP-1 for dogs / pet obesity** — trending vet topic; cover as *news explainer*, not medical advice (per brand voice).
- **Recall tracker** — live-updated page scraping FDA/AAFCO recalls. Permanent SEO asset + newsletter hook.

**14. Community moat.** Competitors (Dogfood Advisor, All About Dog Food) are review-only. Your wedge is *peer-to-peer analytical community*. Options: subreddit, Discord, or a simple comment/Q&A on each review. Pick one, commit.

**15. Measure what matters.** Put GA4 + Search Console + a simple weekly dashboard in place. Track:

| Metric | Target (90d) |
|---|---|
| Organic sessions/mo | 2,000 |
| Avg. session duration | >2 min |
| Newsletter subs | 300 |
| IG followers | 500 |
| IG → site clicks/mo | 200 |

---

## Brand voice spot-check
Voice on-site is tight — "Nalla's Dad", engineer-analytical, no vet authority claimed. Stay disciplined on IG: no emoji-heavy caption soup, no "consult your vet" hedging (it breaks the peer-to-peer tone). Hedge with *"not medical advice — here's what the data says"* instead.

## What I'd do first (Monday morning, 2 hours)
1. Update JSON-LD `sameAs` + footer/header social icons to the correct FB URL (`profile.php?id=61586923685573`).
2. Claim an FB Page username → re-update schema to the clean vanity URL.
3. Fix IG bio typo + add `/start-here/` link.
4. 301 the duplicate carrot-cake and gps-tracker URLs.
5. Draft one reel script: "3 red flags on a dog food label, in 30 seconds" — post to IG, let Business Suite mirror to FB.

That's the highest-leverage 120 minutes on the list.
