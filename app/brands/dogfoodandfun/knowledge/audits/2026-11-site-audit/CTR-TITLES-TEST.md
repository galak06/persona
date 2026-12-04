# CTR title/description test — 6 pages (live 2026-11-17)

Goal: more clicks from pages already ranking on page 1. Changed only the SureRank SEO title + meta description (post H1, slug and content untouched).

**Caveat:** a large share of these impressions are synthetic queries from AI-visibility trackers (e.g. "dog collar vs air fryer", "dogfoodandfun.com alternatives", long prompt-style questions). They never click, so judge results on clicks and on the real queries, not raw CTR.

## Baseline (GSC, 2026-06-08 → 2026-11-16, web)

| Page | Clicks | Impressions | CTR | Avg pos |
|---|---|---|---|---|
| /smart-dog-food-costs/ | 9 | 5,523 | 0.16% | 10.3 |
| /pumpkin-vs-sweet-potato-for-dog-digestion-the-2026-two-week-test/ | 14 | 1,296 | 1.08% | 6.5 |
| /dog-gps-tracker-comparison/ | 1 | 844 | 0.12% | 9.5 |
| /decoding-durability-heavy-chewers/ | 0 | 826 | 0.00% | 7.2 |
| /air-dried-vs-freeze-dried-dog-food-2026-guide/ | 0 | 607 | 0.00% | 6.8 |
| /raw-dog-food-what-2026-studies-say-why-i-chose-not-to-feed-nalla-raw/ | 0 | 478 | 0.00% | 6.0 |

## Old → new

**/smart-dog-food-costs/** (post 3202)
- Title: `%title% - %site_name%` → **Dog Food Cost Per Month: Budget vs Premium vs Fresh**
- Description: Real cost comparison of premium vs. budget dog foods — price per calorie, ingredient quality. Spend smarter without comp… → **What feeding a medium dog really costs per month: budget kibble, premium kibble and fresh delivery like Ollie and Nom Nom, plus the hybrid I use for Nalla.**

**/pumpkin-vs-sweet-potato-for-dog-digestion-the-2026-two-week-test/** (post 4427)
- Title: `%title% - %site_name%` → **Pumpkin vs Sweet Potato for Dogs: 2-Week Digestion Test**
- Description: There is no dignified way to say this: Nalla—my 50-lb fluffy shepherd mix—had the runny poops. At first, I figured it wa… → **Pumpkin or sweet potato for a dog with loose stool? I tested both on Nalla for two weeks: nutrition side by side, what firmed things up, and how to add each.**

**/dog-gps-tracker-comparison/** (post 2977)
- Title: `%title% - %site_name%` → **AirTag vs Fi Collar for Dogs: Which Tracker to Trust**
- Description: AirTag vs. Fi Collar compared for dog tracking — accuracy, battery life, escape detection, and price. Honest review from… → **AirTag vs Fi for dog tracking: Bluetooth range vs real GPS, battery life, escape alerts and cost, plus Tractive and Halo, and the tracker I chose for Nalla.**

**/decoding-durability-heavy-chewers/** (post 3193)
- Title: `Best Heavy Chewer Dog Toys 2026 - %site_name%` → **Durable Dog Toys for Aggressive Chewers (2026 Picks)**
- Description: Nalla stress-tested 12 dog toys for heavy chewers in 2026 — what held up, what shredded, and what is actually worth the … → **How to tell a truly durable chew toy from a “tough” label, and the picks worth buying for heavy chewers, from KONG and Nylabone to Benebone and Goughnuts.**

**/air-dried-vs-freeze-dried-dog-food-2026-guide/** (post 4430)
- Title: `%title% - %site_name%` → **Air-Dried vs Freeze-Dried Dog Food: Cost & Test (2026)**
- Description: Every other booth at the 2026 Global Pet Expo was shouting about air-dried or freeze-dried dog food. “Pick me!” “No, pic… → **Air-dried vs freeze-dried dog food side by side: how each is made, cost per meal, convenience, and a simple way to choose the right one for your dog.**

**/raw-dog-food-what-2026-studies-say-why-i-chose-not-to-feed-nalla-raw/** (post 4187)
- Title: `%title% - %site_name%` → **Is Raw Dog Food Safe? What 2026 Studies Show**
- Description: I read the 2026 raw feeding data before deciding what goes in Nalla's bowl. What it supports, what it doesn't, and why I… → **What 2026 research says about raw dog food: pathogens, nutrition and recent recalls, why vets push back, and the safer fresh-food options I use for Nalla.**

## How to measure

- Re-check on **2026-12-08** (3 weeks): compare clicks for these 6 URLs, 2026-11-17 → 12-07 vs the 21 days before 11-17.
- Speed it up: in Search Console → URL Inspection → *Request indexing* for each URL, after purging the Cloudflare cache.
- Rollback: restore `page_title` / `page_description` from `backup/ctr-titles/surerank-post-<id>.json` via `POST /wp-json/surerank/v1/post/settings`.
