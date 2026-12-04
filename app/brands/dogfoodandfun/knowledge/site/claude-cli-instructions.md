# Claude CLI — Dog Food & Fun: Sequential Task Instructions
**Site:** dogfoodandfun.com (WordPress)  
**Rule:** Complete each task fully. Run all validation checks. Only move to the next task after ALL checks pass. Report results after each validation block.

---

## ⚡ BEFORE YOU START — Permission & Dependency Check

Run this block first. Do not proceed to Task 1 until all checks pass.

### Instructions

1. Detect the WordPress root path:
   ```bash
   find / -name "wp-config.php" -not -path "*/node_modules/*" 2>/dev/null | head -5
   ```
   If found, set `WP_ROOT` to the directory containing `wp-config.php`.  
   If not found, ask the user: **"I could not locate wp-config.php. Please provide the full path to your WordPress root directory."**

2. Check WP-CLI availability:
   ```bash
   wp --info 2>/dev/null || echo "WP-CLI NOT FOUND"
   ```
   If `WP-CLI NOT FOUND`: ask the user: **"WP-CLI is not installed or not in PATH. Should I install it, or would you like to provide the path manually?"**

3. Check write permission on the WordPress root:
   ```bash
   touch "$WP_ROOT/.permission_test" && rm "$WP_ROOT/.permission_test" && echo "WRITE OK" || echo "WRITE DENIED"
   ```
   If `WRITE DENIED`: ask the user: **"I don't have write permission to the WordPress directory. Do you want to adjust permissions, or run tasks as a different user?"**

4. Check database connectivity via WP-CLI:
   ```bash
   wp db check 2>&1 | tail -3
   ```
   If error: ask the user: **"WP-CLI cannot connect to the database. Is the database running? Should I check wp-config.php credentials?"**

5. Check FTP/SSH access (if direct file operations are needed):
   ```bash
   wp eval 'echo get_bloginfo("url");' 2>/dev/null || echo "WP EVAL FAILED"
   ```
   If `WP EVAL FAILED`: ask the user: **"WP-CLI can't bootstrap WordPress. This usually means a missing dependency or wrong WP root path. Please confirm the WordPress root path and that all WordPress files are present."**

6. Check if Rank Math or Yoast is active (needed for Tasks 3, 4, 5, 6):
   ```bash
   wp plugin list --field=name --status=active | grep -E "rank-math|wordpress-seo"
   ```
   Report which SEO plugin is active. If neither: ask the user: **"No SEO plugin (Rank Math or Yoast) detected. Tasks 3–6 write SEO meta fields — should I proceed without them, or install one first?"**

7. Check Astra theme is active:
   ```bash
   wp theme list --status=active --field=name
   ```
   If result is NOT `astra`: ask the user: **"The active theme does not appear to be Astra. All posts and pages are built for Astra. Should I continue anyway, or is there a different active theme name to confirm?"**

8. Check Elementor plugin is active:
   ```bash
   wp plugin list --field=name --status=active | grep -i elementor
   ```
   If not found: ask the user: **"Elementor is not active. All content tasks require Elementor to be installed and active. Please activate Elementor before continuing."**

9. Detect Elementor version and Pro status:
   ```bash
   wp plugin get elementor --field=version 2>/dev/null
   wp plugin list --field=name --status=active | grep "elementor-pro"
   ```
   Report the version and whether Elementor Pro is active. Store as `ELEMENTOR_PRO=true/false` for use in later tasks.

10. Check disk space available:
    ```bash
    df -h "$WP_ROOT" | tail -1
    ```
    If available space is under 100MB: warn the user before proceeding.

11. **Check current published post count** (important after any content cleanup):
    ```bash
    wp post list --post_type=post --post_status=publish --format=count
    wp post list --post_type=page --post_status=publish --format=count
    ```
    Report both counts. If total published posts < 5, warn the user:
    **"Only [X] published posts found. Tasks 3 and 4 both require at least 3 posts — if there aren't enough, those tasks will operate on whatever exists. Confirm you want to continue."**

### Permission Check Pass Criteria

All of the following must be true before proceeding to Task 1:
- [ ] WordPress root path confirmed
- [ ] WP-CLI is available and functional
- [ ] Write permission confirmed on WP root
- [ ] Database connection successful
- [ ] WP-CLI can bootstrap WordPress (`wp eval` works)
- [ ] SEO plugin status known (Rank Math or Yoast — or user has acknowledged absence)
- [ ] Astra theme confirmed active
- [ ] Elementor plugin confirmed active
- [ ] Elementor version + Pro status recorded
- [ ] Published post/page count recorded (warn if < 5 posts)

If any check fails, **stop and ask the user to resolve it before continuing.**  
Report: `✅ PREFLIGHT COMPLETE — PROCEED TO TASK 1` only when all boxes are checked.

---

## HOW TO USE THIS FILE

Paste one task block at a time into Claude CLI. Do not paste the next task until the current one reports `✅ TASK COMPLETE — PROCEED TO NEXT`.

Claude CLI has access to the WordPress file system. Assume the WordPress root is at the path you've been given. Use WP-CLI where available, or read/write files directly.

### 🖼️ Featured Images (required on every post and page)

Every post and page must have a featured image set. Without it, blog grid cards and social sharing previews will be blank. After creating any post or page, set the featured image:
```bash
# First upload an image to the media library (if not already uploaded)
ATTACHMENT_ID=$(wp media import /path/to/image.jpg --title="[descriptive title]" --porcelain)

# Then set it as featured image on the post
wp post meta update [POST_ID] _thumbnail_id $ATTACHMENT_ID
```
If no custom image is available, use an existing attachment from the media library:
```bash
wp media list --fields=ID,title --format=table  # find an appropriate image
wp post meta update [POST_ID] _thumbnail_id [ATTACHMENT_ID]
```

---

### 🎨 Astra + Elementor — Global Rules (apply to ALL tasks)

This site uses **Astra theme** and **Elementor page builder**. Every post and page must be created with these constraints in mind:

1. **No Gutenberg blocks.** Do not output `<!-- wp:... -->` block markup. Elementor does not use Gutenberg's block format. All content must be clean semantic HTML.

2. **Elementor meta must be set on every created/updated post or page.** After any `wp post create` or `wp post update`, always run:
   ```bash
   wp post meta update [ID] _elementor_edit_mode "builder"
   wp post meta update [ID] _elementor_template_type "wp-post"  # or "wp-page" for pages
   ```
   This tells Elementor to treat the post as an Elementor-managed document. Without this, Elementor may overwrite your content on first save.

3. **FAQ sections use Schema-marked HTML, not Gutenberg FAQ blocks.** See Task 3 for the exact format.

4. **Astra-compatible layout classes.** When generating HTML for posts or pages, wrap content sections in standard `<div>` containers. Do not use Elementor's internal JSON format (`_elementor_data`) — content should be readable as plain HTML and visually editable in Elementor after import.

5. **After each WP-CLI post creation, verify Elementor meta was set:**
   ```bash
   wp post meta get [ID] _elementor_edit_mode
   ```
   Expected output: `builder`. If blank or missing, re-run the meta update command.

---

---

# TASK 1 — WordPress Content Audit

## Objective
Produce a full inventory of every published post and page on the site, scored by SEO health and content freshness.

## Instructions

1. List all published posts using WP-CLI:
   ```
   wp post list --post_type=post --post_status=publish --fields=ID,post_title,post_date,post_modified --format=csv
   ```
   If WP-CLI is unavailable, read the posts directly from the WordPress database export or XML export file provided.

2. For each post, extract:
   - Post title
   - Publish date
   - Last modified date
   - Word count (count words in post_content)
   - Whether a focus keyword is set (check `_yoast_wpseo_focuskw` or `rank_math_focus_keyword` meta)
   - Whether an SEO title is set
   - Whether a meta description is set
   - Number of images
   - Number of images missing alt text

3. Output a markdown table with these columns:
   ```
   | ID | Title | Published | Word Count | Focus KW | Meta Desc | Missing Alt | Score | Action |
   ```

4. Score each post:
   - 🟢 Keep: >800 words, has focus keyword, has meta description, published <12 months ago
   - 🟡 Update: >400 words but missing keyword or meta, or >12 months old
   - 🔴 Thin/Fix: <400 words OR no keyword AND no meta description

5. Save the full table to a file called `content-audit.md` in the site root or a `/reports/` folder.

## Validation Checks

- [ ] Total post count matches what you see in WordPress admin (wp-admin/edit.php)
- [ ] Every post has a Score assigned (no blanks)
- [ ] At least one post is tagged 🔴 (if all posts are 🟢, re-check the word count logic)
- [ ] `content-audit.md` file exists and is readable
- [ ] Table renders correctly in markdown (pipe-separated, no broken rows)

## Pass Criteria
All 5 boxes checked → report: `✅ TASK 1 COMPLETE — PROCEED TO TASK 2`  
Otherwise → fix the failing checks and re-validate before moving on.

---

---

# TASK 2 — Fix Missing Alt Text on All Images

## Objective
Every image in every published post must have a descriptive, SEO-relevant alt text. No empty `alt=""` attributes.

## Instructions

1. Using the content audit from Task 1, identify all posts with missing alt text.

2. For each post with missing alt text:
   a. Read the post content
   b. Find every `<img>` tag where `alt` is empty (`alt=""`) or missing entirely
   c. Generate alt text using this formula:
      - Describe what the image likely shows based on: the image filename, the surrounding paragraph text, and the post title
      - Format: `[subject] – [context]` e.g. `Nalla eating Orijen kibble – dog food review`
      - Keep under 125 characters
      - Include the post's focus keyword naturally if it fits
   d. Write the updated post content back (replace old `<img>` tags with fixed ones)

3. Also update the WordPress media library alt text for each image:
   ```
   wp post update [attachment_ID] --meta_input='{"_wp_attachment_image_alt":"[your alt text]"}'
   ```
   > **Note:** The media library has been recently cleaned — only update alt text for attachments that still exist and are attached to published posts. Verify attachment exists before updating:
   > ```bash
   > wp post get [attachment_ID] --field=post_status 2>/dev/null || echo "ATTACHMENT NOT FOUND"
   > ```
   > Skip any attachment that returns `ATTACHMENT NOT FOUND`.

4. After updating all posts, generate a report: `alt-text-report.md` listing:
   - Post title
   - Number of images fixed
   - The alt text written for each

## Validation Checks

- [ ] Run a grep across all post content for `alt=""` — result must be zero matches
- [ ] Run a grep for `<img` tags without any `alt` attribute — result must be zero matches
- [ ] `alt-text-report.md` exists and lists every fixed image
- [ ] No alt text exceeds 125 characters (check with a character count)
- [ ] At least one alt text contains a relevant keyword (spot-check 3 random entries)

## Pass Criteria
All 5 boxes checked → report: `✅ TASK 2 COMPLETE — PROCEED TO TASK 3`

---

---

# TASK 3 — Add FAQ Blocks to Top 3 Posts

## Objective
Add a properly structured FAQ section to the 3 highest-traffic (or highest word-count) posts. This is the #1 trigger for Google AI Overview citations.

## Instructions

1. From the content audit (Task 1), identify the top 3 posts by word count (or by traffic if Google Analytics data is available).

2. For each post:
   a. Read the full post content
   b. Identify the post's topic and focus keyword
   c. Generate 4–6 FAQ questions and answers that:
      - Are questions real dog owners would Google (use "People Also Ask" style phrasing)
      - Directly answer in 2–4 sentences each
      - Include the focus keyword in at least 2 answers naturally
      - Do NOT repeat information already in the post body — add new value
   d. Format the FAQ as **Schema-marked semantic HTML** (Elementor-compatible — no Gutenberg block wrappers):

   ```html
   <div class="dff-faq-section" itemscope itemtype="https://schema.org/FAQPage">
     <h2>Frequently Asked Questions</h2>

     <div class="dff-faq-item" itemscope itemprop="mainEntity" itemtype="https://schema.org/Question">
       <h3 itemprop="name">[Question 1]</h3>
       <div itemscope itemprop="acceptedAnswer" itemtype="https://schema.org/Answer">
         <div itemprop="text">[Answer 1]</div>
       </div>
     </div>

     <div class="dff-faq-item" itemscope itemprop="mainEntity" itemtype="https://schema.org/Question">
       <h3 itemprop="name">[Question 2]</h3>
       <div itemscope itemprop="acceptedAnswer" itemtype="https://schema.org/Answer">
         <div itemprop="text">[Answer 2]</div>
       </div>
     </div>

     <!-- repeat for each question -->
   </div>
   ```

   > **Why this format?** Gutenberg FAQ block markup (`<!-- wp:rank-math/faq-block -->`) is not rendered by Elementor. This Schema.org HTML is framework-agnostic, renders correctly in Elementor, and is fully eligible for Google FAQ rich results and AI Overview citations.

   e. Append the FAQ block to the END of the post content, after the conclusion paragraph, before any author bio or related posts section.

3. Update each post in WordPress:
   ```
   wp post update [ID] --post_content="$(cat updated_post_[ID].html)"
   ```

4. Save each updated post to a file: `faq-post-[ID].md` for review.

## Validation Checks

- [ ] Exactly 3 posts were updated (not more, not fewer — focus beats quantity here)
- [ ] Each FAQ has a minimum of 4 questions
- [ ] No FAQ question is longer than 60 characters (Google truncates longer questions in AI Overviews)
- [ ] Each answer is 40–120 words (check word count per answer)
- [ ] The FAQ block appears AFTER the main content — not in the middle of the post
- [ ] The focus keyword appears naturally in at least 2 answers per post
- [ ] Validate the HTML is well-formed (no unclosed tags) using an HTML parser or xmllint

## Pass Criteria
All 7 boxes checked → report: `✅ TASK 3 COMPLETE — PROCEED TO TASK 4`

---

---

# TASK 4 — Update Stale Posts (Title + Content Refresh)

## Objective
Update posts tagged 🟡 in the content audit that are over 12 months old. Refresh titles, expand thin sections, and add the current year. Target up to 3 posts — use all available 🟡 posts if fewer than 3 exist (this is expected after a content cleanup).

## Instructions

1. From `content-audit.md`, count how many 🟡 posts exist:
   - If 3 or more → select the 3 with the oldest `post_modified` date
   - If 1 or 2 → process all of them and note in the report: `"Only [X] stale posts found after cleanup — processed all available"`
   - If 0 → skip this task and report: `"No stale posts found — content is current. ✅ TASK 4 SKIPPED — PROCEED TO TASK 5"`

2. For each post:
   a. Read the full post content
   b. Update the SEO title: add "2026" if not already present  
      e.g. "Best Grain-Free Dog Food" → "Best Grain-Free Dog Food (2026 Update)"
   c. Rewrite the introduction paragraph (first 150 words) to:
      - Sound fresh and current
      - Mention the current year naturally
      - Hook the reader in the first sentence ("If you've been feeding your dog X, here's what's changed in 2026...")
   d. Identify the thinnest section (fewest words relative to its heading) and expand it by 150–200 words with new, relevant information
   e. Update the meta description (Rank Math/Yoast field) to include "2026" and a clear value statement under 155 characters
   f. Change `post_modified` date to today:
      ```
      wp post update [ID] --post_modified="$(date +%Y-%m-%d) 00:00:00" --post_modified_gmt="$(date -u +%Y-%m-%d) 00:00:00"
      ```

3. Save a diff for each post: original intro vs. new intro, original meta vs. new meta.

## Validation Checks

- [ ] All processed posts have "2026" in their SEO title
- [ ] All processed posts have an updated meta description under 155 characters
- [ ] Each updated introduction is 120–180 words (not too short, not bloated)
- [ ] Each expanded section added at least 150 new words
- [ ] `post_modified` date on all processed posts is today's date (verify with `wp post get [ID] --field=post_modified`)
- [ ] No broken HTML in updated content (xmllint check)
- [ ] The word "2026" appears at least twice in each updated post (title + body)

## Pass Criteria
All 7 boxes checked → report: `✅ TASK 4 COMPLETE — PROCEED TO TASK 5`  
(If task was skipped due to 0 stale posts: `✅ TASK 4 SKIPPED — PROCEED TO TASK 5`)

---

---

# TASK 5 — Write "How to Read a Dog Food Label" Pillar Post

## Objective
Write and publish (as draft) a complete, SEO-optimized pillar post targeting dog owners who are confused by ingredient labels.

## Post Spec

| Field | Value |
|-------|-------|
| Target keyword | `how to read a dog food label` |
| Secondary keywords | `dog food ingredients explained`, `dog food label Canada` |
| Target word count | 1,400–1,800 words |
| Tone | Nalla's Dad — friendly peer, not a vet, not clinical |
| CTA | Link to a brand review post on dogfoodandfun.com |

## Instructions

1. Write the full post with this structure:
   - **H1:** How to Read a Dog Food Label (Without a Nutrition Degree)
   - **Intro (150 words):** Hook with a relatable moment — "I used to stare at the back of Nalla's food bag completely lost..."
   - **H2:** Why the Ingredient List Is Listed the Way It Is (weight before cooking)
   - **H2:** The First 5 Ingredients Are Everything — Here's What to Look For
   - **H2:** Ingredients That Sound Good But Aren't (named meal vs. meat by-product)
   - **H2:** The Ones to Avoid (BHA, BHT, artificial colours, corn syrup)
   - **H2:** Canadian vs. US Labels — What's Different?
   - **H2:** What Nalla's Current Food Looks Like (personal example with real brand)
   - **FAQ block** (4 questions, use Task 3 format)
   - **Conclusion + CTA**

2. Weave in the focus keyword `how to read a dog food label` in:
   - H1
   - First 100 words of body
   - At least one H2 (rewrite naturally)
   - Meta description

3. Write the Rank Math / Yoast meta fields:
   - SEO Title: `How to Read a Dog Food Label — Nalla's Dad Guide (2026)`
   - Meta description (under 155 chars): `Confused by dog food labels? Nalla's Dad breaks down exactly what to look for — and what to avoid — in simple, honest terms.`

4. Save as `post-dog-food-label.md` and also generate a WordPress-ready HTML version.

5. Create the post as a draft in WordPress and set Elementor meta:
   ```bash
   POST_ID=$(wp post create \
     --post_title="How to Read a Dog Food Label (Without a Nutrition Degree)" \
     --post_status=draft \
     --post_content="$(cat post-dog-food-label.html)" \
     --porcelain)
   wp post meta update $POST_ID _elementor_edit_mode "builder"
   wp post meta update $POST_ID _elementor_template_type "wp-post"
   echo "Created post ID: $POST_ID"
   ```

## Validation Checks

- [ ] Word count is between 1,400 and 1,800 words
- [ ] H1 contains the exact phrase "dog food label"
- [ ] Focus keyword appears in the first 100 words of the body
- [ ] All 6 H2s are present and non-empty
- [ ] FAQ block contains exactly 4 questions in valid HTML
- [ ] Meta description is under 155 characters
- [ ] The Canadian angle (H2 on CA vs. US labels) is at least 150 words
- [ ] Tone check: no sentences starting with "As an AI" or clinical phrases like "it is recommended that" — read it as Nalla's Dad would speak
- [ ] Post exists in WordPress as a draft (verify: `wp post list --post_status=draft`)

## Pass Criteria
All 9 boxes checked → report: `✅ TASK 5 COMPLETE — PROCEED TO TASK 6`

---

---

# TASK 6 — Write "Best Budget Dog Food Canada 2026" Pillar Post

## Objective
Write the Canada-focused roundup post targeting dog owners who want quality without overpaying.

## Post Spec

| Field | Value |
|-------|-------|
| Target keyword | `best budget dog food Canada` |
| Secondary keywords | `affordable dog food Canada 2026`, `cheap good dog food Canada` |
| Target word count | 1,600–2,000 words |
| Format | Roundup — 5 to 7 picks with pros/cons per pick |
| Tone | Honest, opinionated, Nalla's Dad — "here's what I'd actually buy on a budget" |

## Instructions

1. Write the full post with this structure:
   - **H1:** Best Budget Dog Food Canada 2026 — Honest Picks That Won't Break the Bank
   - **Intro (150 words):** Acknowledge that premium fresh food is great but not everyone can spend $200/month. Set up the "best value" angle.
   - **H2:** What "Budget" Actually Means (set price expectation: under $80/month for a medium dog)
   - **H2:** Our Top Picks (use sub-H3 for each brand):
     - Pick 5–7 brands available in Canada (include at least 2 Canadian-made brands: e.g., Acana Heritage, Purina Pro Plan, PC Nutrition First, Kirkland Signature, Now Fresh Grain-Free, Royal Canin)
     - For each: Price estimate per month (medium dog), Pros (2–3 bullet points), Cons (1–2 honest bullet points), Who it's best for
   - **H2:** What to Avoid in Cheap Dog Food (the ingredients red flags)
   - **H2:** How to Stretch Your Dog Food Budget (bulk buying, mixing with fresh toppers)
   - **FAQ block** (4 questions)
   - **Conclusion:** "What does Nalla eat when we're watching the budget?"

2. Be honest — if a brand has a known downside, say so. This is what differentiates dogfoodandfun.com from retail blog content.

3. Meta fields:
   - SEO Title: `Best Budget Dog Food Canada 2026 — Honest Picks From Nalla's Dad`
   - Meta description: `Looking for affordable dog food in Canada that's actually good? Here are 6 honest picks from a real dog owner — no affiliate fluff.`

4. Save as `post-budget-dog-food-canada.md` + HTML version.

5. Create as WordPress draft and set Elementor meta:
   ```bash
   POST_ID=$(wp post create \
     --post_title="Best Budget Dog Food Canada 2026 — Honest Picks That Won't Break the Bank" \
     --post_status=draft \
     --post_content="$(cat post-budget-dog-food-canada.html)" \
     --porcelain)
   wp post meta update $POST_ID _elementor_edit_mode "builder"
   wp post meta update $POST_ID _elementor_template_type "wp-post"
   echo "Created post ID: $POST_ID"
   ```

## Validation Checks

- [ ] Word count is between 1,600 and 2,000 words
- [ ] Exactly 5–7 brands are reviewed (not fewer)
- [ ] At least 2 Canadian-made brands are included
- [ ] Every brand has: price estimate, pros, cons, and "best for" line
- [ ] H1 contains `budget dog food Canada`
- [ ] Meta description mentions "Canada" and is under 155 characters
- [ ] The "what to avoid" section is at least 200 words
- [ ] No sentence sounds like marketing copy for the brands (honest tone check)
- [ ] FAQ block is present and valid
- [ ] Post exists as WordPress draft

## Pass Criteria
All 10 boxes checked → report: `✅ TASK 6 COMPLETE — PROCEED TO TASK 7`

---

---

# TASK 7 — Write First "What Nalla Ate This Week" Post

## Objective
Launch the signature recurring series — a diary-style post from Nalla's Dad about what Nalla actually ate, how she reacted, and honest observations.

## Post Spec

| Field | Value |
|-------|-------|
| Target keyword | `[brand name] dog food review` (use the food Nalla is currently eating) |
| Word count | 600–900 words |
| Format | Diary / personal narrative |
| Tone | Casual, fun, like texting a friend who also has a dog |
| Cadence | Monthly — this is the first edition |

## Instructions

1. Before writing, ask (or assume based on context): What brand/food is Nalla currently eating? Use that as the primary food for this post.

2. Write the post with this structure:
   - **H1:** What Nalla Ate This Week — April 2026 Edition
   - **Intro (80 words):** Set the scene casually. What happened this month with food?
   - **H2:** This Month's Main: [Brand Name]
     - What it is, why you tried/continued it
     - How Nalla reacted (energy, coat, poop, enthusiasm at bowl time — yes, really)
     - Would you buy it again?
   - **H2:** The Treat Situation (optional add-on)
     - What treats Nalla had this month, quick honest take
   - **H2:** Nalla's Verdict (fun section)
     - Write this AS Nalla — imagined dog perspective, playful, 3–4 sentences
   - **Closing:** Tease next month's food trial or question for readers

3. Add social proof prompt at the end:
   > "What's your dog eating this month? Drop the brand in the comments 👇"

4. Meta fields:
   - SEO Title: `What Nalla Ate This Week — April 2026 | Dog Food & Fun`
   - Meta description: `Nalla's Dad shares an honest, no-fluff update on what we've been feeding Nalla this month — real reactions, real verdict.`

5. Save as `post-what-nalla-ate-april-2026.md` + HTML.

6. Create as WordPress draft and set Elementor meta:
   ```bash
   POST_ID=$(wp post create \
     --post_title="What Nalla Ate This Week — April 2026 Edition" \
     --post_status=draft \
     --post_content="$(cat post-what-nalla-ate-april-2026.html)" \
     --porcelain)
   wp post meta update $POST_ID _elementor_edit_mode "builder"
   wp post meta update $POST_ID _elementor_template_type "wp-post"
   echo "Created post ID: $POST_ID"
   ```

## Validation Checks

- [ ] Word count is 600–900 (tight is right for this format)
- [ ] "Nalla's Verdict" section exists and is written in Nalla's voice (first-person dog)
- [ ] Post ends with a direct question to readers (engagement hook)
- [ ] No medical claims, no "this food cured X condition" language
- [ ] At least one specific observation about Nalla's physical reaction (coat, energy, stool quality — pick one)
- [ ] Tone check: sounds like a person, not a review site
- [ ] Post exists as WordPress draft

## Pass Criteria
All 7 boxes checked → report: `✅ TASK 7 COMPLETE — PROCEED TO TASK 8`

---

---

# TASK 8 — Build Canadian Dog Food Brand Comparison Table

## Objective
Create a permanent, linkable resource page listing Canadian dog food brands with honest ratings. This becomes a backlink magnet and internal linking hub.

## Page Spec

| Field | Value |
|-------|-------|
| Page title | Canadian Dog Food Brands — Complete Guide & Ratings (2026) |
| Target keyword | `Canadian dog food brands` |
| Format | WordPress Page (not post) |
| Word count | 1,000–1,400 words (intro + table + explanations) |

## Instructions

1. Research (from your existing knowledge or the competitive brief) and list 15–20 Canadian dog food brands. Include:
   - Acana / Orijen (Champion Petfoods — Alberta)
   - Petcurean brands: Now Fresh, Go! Solutions, Summit, Gather
   - Farmina (distributed in Canada)
   - PC Nutrition First (President's Choice — Loblaws)
   - Performatrin (PetSmart Canada)
   - Smack Pet Food (BC)
   - Rollover Premium Pet Food (BC)
   - Wood Mountain Naturals (Saskatchewan)
   - Carna4 (Toronto)
   - Open Farm (Toronto)
   - Add any others you know from Nalla's experience

2. Build an HTML table with these columns:
   ```
   | Brand | Made In | Type | Price Range (monthly, med dog) | Nalla's Rating | Notes |
   ```
   - Price Range: $ (<$50), $$ ($50–$100), $$$ ($100–$150), $$$$ (>$150)
   - Nalla's Rating: 1–5 paws 🐾
   - Notes: One honest sentence

3. Write a 200-word intro explaining why Canadian-made dog food matters (shorter supply chain, CFIA regulation, fresh ingredients).

4. Write a 150-word "How We Rate" section explaining the rating methodology (ingredient quality, price-value, Nalla's real-world reaction, Canadian sourcing).

5. Add internal links: for any brand that already has a dedicated review post on dogfoodandfun.com, link the brand name to that post.

6. Create as a WordPress **page** (not post) and set Elementor meta:
   ```bash
   PAGE_ID=$(wp post create \
     --post_type=page \
     --post_title="Canadian Dog Food Brands — Complete Guide & Ratings (2026)" \
     --post_status=draft \
     --post_content="$(cat page-canadian-brands.html)" \
     --porcelain)
   wp post meta update $PAGE_ID _elementor_edit_mode "builder"
   wp post meta update $PAGE_ID _elementor_template_type "wp-page"
   echo "Created page ID: $PAGE_ID"
   ```

## Validation Checks

- [ ] Table contains at least 15 brands
- [ ] Every row has all 6 columns filled (no blanks)
- [ ] At least 3 different provinces are represented in "Made In" column
- [ ] Price ranges are realistic (spot check 2–3 brands against known pricing)
- [ ] "How We Rate" section is present and explains the methodology
- [ ] Page exists as WordPress draft (type=page, not type=post)
- [ ] At least 1 internal link exists in the table (to an existing review)
- [ ] Target keyword `Canadian dog food brands` appears in H1, first paragraph, and meta description

## Pass Criteria
All 8 boxes checked → report: `✅ TASK 8 COMPLETE — PROCEED TO TASK 9`

---

---

# TASK 9 — Generate n8n Workflow: Blog Post → Social Media Pipeline

## Objective
Output a ready-to-import n8n workflow JSON that automates: new WordPress post → generate Instagram caption + Facebook post + Reel script via Claude API.

## Instructions

1. Generate a complete n8n workflow JSON with these nodes:

   **Node 1 — WordPress Trigger**
   - Trigger: `On New Post Published` (WordPress webhook or polling)
   - Extracts: post title, post excerpt, post URL, post category, featured image URL

   **Node 2 — Claude API (Instagram Caption)**
   - Model: `claude-opus-4-6` or `claude-sonnet-4-6`
   - System prompt: `You are Nalla's Dad, a relatable dog owner who runs dogfoodandfun.com. Write casual, fun Instagram captions in first person. Never sound like a brand. Always end with a question for followers.`
   - User prompt: `Write an Instagram caption for this blog post: Title: {{title}} | Summary: {{excerpt}} | URL: {{url}}. Include 6-8 relevant hashtags at the end. Max 300 characters before hashtags.`

   **Node 3 — Claude API (Facebook Post)**
   - Same model
   - System prompt: same as above
   - User prompt: `Write a Facebook post for this blog post: Title: {{title}} | Summary: {{excerpt}} | URL: {{url}}. Facebook audiences prefer slightly longer posts. Include the URL at the end. Target 150-200 words. No hashtags.`

   **Node 4 — Claude API (Reel Script)**
   - User prompt: `Write a 30-second spoken Reel script for this blog post topic: {{title}}. Hook in first 3 words. No filler words. Conversational Nalla's Dad voice. End with a CTA to visit dogfoodandfun.com. Format as: [HOOK] [MAIN POINT] [CTA]`

   **Node 5 — Save to Google Sheets or Airtable (optional)**
   - Saves: date, post title, Instagram caption, Facebook post, Reel script, post URL
   - This is your content calendar log

   **Node 6 — Slack/Email Notification (optional)**
   - Sends you the 3 generated pieces for review before publishing

2. Output the full workflow as valid n8n JSON that can be imported via n8n UI → Import from JSON.

3. Also output a plain-English setup guide (50–100 words) explaining what credentials need to be added (WordPress API key, Claude API key, Google Sheets credentials).

4. Save as `n8n-social-pipeline.json` and `n8n-setup-guide.md`.

## Validation Checks

- [ ] JSON is valid (parse it with `python3 -m json.tool n8n-social-pipeline.json`)
- [ ] All 4 required nodes are present (Trigger, Instagram, Facebook, Reel)
- [ ] Claude model name in JSON matches a real model string (`claude-sonnet-4-6` or `claude-opus-4-6`)
- [ ] System prompt for each Claude node includes "Nalla's Dad" persona
- [ ] Instagram caption prompt enforces the 300-character limit
- [ ] Setup guide lists all required credentials
- [ ] The Reel script prompt enforces 30-second format

## Pass Criteria
All 7 boxes checked → report: `✅ TASK 9 COMPLETE — PROCEED TO TASK 10`

---

---

# TASK 10 — Write About Page + Author Bio

## Objective
Create a compelling About page and a reusable author bio block that signals expertise to both readers and Google's AI Overview system.

## Instructions

1. Write the About page (400–600 words) with this structure:
   - **Opening:** Who is Nalla's Dad? (real person, real dog, no agenda)
   - **The story:** How did dogfoodandfun.com start? What frustrated you about existing dog food info?
   - **The mission:** Honest reviews, no vet pretending, no affiliate-first bias
   - **Meet Nalla:** 2 paragraphs about Nalla herself (breed, age, personality, food quirks)
   - **What you'll find here:** Types of content (reviews, guides, monthly diary)
   - **CTA:** "Follow along on Instagram" + newsletter opt-in

2. Write the author bio (75–100 words for the WordPress author bio field):
   - Starts with: "Nalla's Dad is a [city]-based dog owner who's spent [X] years obsessing over what goes in his dog's bowl."
   - Mentions: the blog, Nalla, honest/independent approach
   - No medical claims, no nutritionist title
   - Ends with a personality line (e.g., "When not reading ingredient labels, he's running with Nalla or cooking something that smells too good to share.")

3. Update the WordPress author profile — **both** the bio and the display name:
   ```bash
   wp user update [user_ID] --description="[author bio text]"
   wp user update [user_ID] --display_name="Nalla's Dad"
   ```
   > **Why:** Posts default to showing the WordPress account name as the byline. Setting `--display_name` ensures every post reads "By Nalla's Dad" rather than "By Dog Food & Fun" or the account username.

4. Create the About page as a WordPress page (publish-ready, not draft) and set Elementor meta:
   ```bash
   PAGE_ID=$(wp post create \
     --post_type=page \
     --post_title="About — Nalla's Dad & Dog Food & Fun" \
     --post_name="about-me" \
     --post_status=publish \
     --post_content="$(cat page-about.html)" \
     --porcelain)
   wp post meta update $PAGE_ID _elementor_edit_mode "builder"
   wp post meta update $PAGE_ID _elementor_template_type "wp-page"
   echo "Created About page ID: $PAGE_ID"
   ```
   > **Note:** The slug is `about-me` (not `about`) — this matches the live site's nav menu link. If you use `about`, the nav will 404 until you update the menu.

## Validation Checks

- [ ] About page word count is 400–600 words
- [ ] Page mentions "Nalla" at least 5 times
- [ ] No sentence makes a medical or veterinary claim
- [ ] Author bio is 75–100 words
- [ ] Author bio is updated in the WordPress user profile (`wp user get [ID] --field=description`)
- [ ] About page is published (not draft) — `wp post list --post_type=page --post_status=publish`
- [ ] The mission statement is clear in one sentence (find and highlight it)
- [ ] CTA to Instagram or newsletter is present

## Pass Criteria
All 8 boxes checked → report: `✅ TASK 10 COMPLETE — ALL TASKS DONE`

---

---

## COMPLETION SUMMARY

When all 10 tasks are complete, output a final report with:

```
## Dog Food & Fun — Implementation Summary

Completed: [date]

### Tasks Completed
1. ✅ Content Audit — [X] posts audited, [Y] flagged for update
2. ✅ Alt Text — [X] images fixed across [Y] posts
3. ✅ FAQ Blocks — Added to posts: [titles]
4. ✅ Post Updates — Refreshed: [titles]
5. ✅ Pillar Post: Dog Food Label — [word count] words, saved as draft
6. ✅ Pillar Post: Budget Canada — [word count] words, saved as draft
7. ✅ What Nalla Ate: April 2026 — saved as draft
8. ✅ Canadian Brand Table — [X] brands, saved as draft page
9. ✅ n8n Workflow — JSON exported, setup guide saved
10. ✅ About Page + Bio — published

### Files Created
- content-audit.md
- alt-text-report.md
- post-dog-food-label.md + .html
- post-budget-dog-food-canada.md + .html
- post-what-nalla-ate-april-2026.md + .html
- page-canadian-brands.md + .html
- n8n-social-pipeline.json
- n8n-setup-guide.md
- page-about.md + .html

### Next Steps (manual)
- Review and publish the 3 draft posts
- Import n8n-social-pipeline.json into n8n and add credentials
- Submit sitemap to Google Search Console
- Set up email opt-in on the blog
```
