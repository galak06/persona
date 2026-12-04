# DogFoodAndFun — Social Media Automation Agent Plan

## What It Does

Three automated agents run on a schedule via `claude -p` CLI:

1. **Facebook Scanner** — scans your joined groups for posts where a helpful comment from Nalla's Dad would add real value and drive traffic
2. **Instagram Scanner** — scans target hashtags for posts to like and engage with
3. **Comment Composer** — drafts comments in Nalla's Dad voice, validates quality, posts after your approval
4. **Group Scout** — finds new groups to join monthly (uses existing `fb-group-scout` skill)

---

## Architecture

```
claude -p "run social media scan"
        │
        ├── fb-scanner        → scans joined FB groups, scores posts by relevance
        ├── ig-scanner        → scans IG hashtags, queues posts to like/comment
        ├── comment-composer  → drafts + validates + posts comments (with your OK)
        ├── group-scout       → monthly: find & join new groups
        └── activity-logger   → logs everything to Excel + JSON
```

---

## File Structure

```
dogfoodandfun-social-automation/
│
├── CLAUDE.md                      ← Project root: agents, tools, rate limits
│
├── .claude/
│   ├── config.json                ← Rate limits, platform settings
│   ├── skills/
│   │   ├── fb-scanner/SKILL.md
│   │   ├── ig-scanner/SKILL.md
│   │   ├── comment-composer/SKILL.md
│   │   └── activity-logger/SKILL.md
│   └── state/
│       ├── dedup_cache.json       ← Posts already engaged (60-day rolling)
│       ├── rate_limit_tracker.json← Daily action counts per platform
│       └── last_run.json          ← Timestamps of last runs
│
├── data/
│   ├── facebook_groups_tracker.xlsx ← Existing tracker (Groups DB, Post Log)
│   ├── instagram_accounts.csv     ← Hashtags + accounts to follow
│   ├── post_templates.json        ← Category-based comment templates
│   └── brand_voice_guide.md       ← Nalla's Dad voice rules (DO/DON'T list)
│
├── logs/
│   ├── engagement_log.jsonl       ← Line-delimited JSON of every action
│   ├── errors.log                 ← Rate limits, failed posts, session errors
│   └── audit_trail.json           ← Full timestamp/reason for every action
│
└── lib/
    ├── comment_generator.py       ← Prompt-based comment drafting
    ├── rate_limiter.py            ← Throttle strategy per platform
    └── deduplication.py           ← Check/update dedup_cache.json
```

---

## Required Tools & Permissions

### MCP Servers Required

| MCP Server | Tools Needed | Why |
|---|---|---|
| **Claude in Chrome** | `navigate`, `get_page_text`, `find`, `javascript_tool`, `form_input`, `computer` (click) | Browse Facebook/Instagram, read posts, click buttons, type comments |
| **File System** | `read`, `write`, `edit` | Read/write Excel tracker, JSON state files |
| **Bash** | `bash` | Run Python scripts (rate limiter, dedup, Excel update) |

### Permissions

| Permission | Required For | Risk |
|---|---|---|
| Browser navigation | Scan groups, posts, hashtags | Low |
| DOM read (get_page_text, JS) | Extract post content, member counts | Low |
| Button clicks (computer) | Like, comment, join group | **Medium — rate limit critical** |
| Form input (type text) | Write comment in textarea | **Medium — validate before posting** |
| File read/write | Update Excel, state files | Low |
| No password input | N/A — uses existing browser session | N/A |

**Critical pre-condition:** Browser must already be logged into Facebook and Instagram before running any agent. The agent uses your existing session — it never enters credentials.

---

## Rate Limits (Safety Rails)

| Platform | Action | Daily Limit | Delay Between Actions |
|---|---|---|---|
| Facebook | Comments | **5/day** hard limit | 30–120 sec random |
| Facebook | Group visits | 10/day | 45–180 sec between groups |
| Instagram | Likes | **5/day** hard limit | 10–45 sec random |
| Instagram | Comments | **2/day** hard limit | 2–3 min random |

These are conservative on purpose. Facebook and Instagram both detect bot behavior based on action frequency, not total count. Randomized timing + low volume = safe.

---

## Comment Quality Gates

A comment is only posted if it passes **all** of these:

1. **Relevance score ≥ 0.75** — post must actually be about dog food, GPS, running, or nutrition (not just a keyword match)
2. **Voice validation** — no medical jargon, no salesy language, ends with a question
3. **No duplicate** — post not already engaged in last 60 days (dedup cache check)
4. **Rate limit clear** — daily action count not exceeded
5. **User approval** — always required for: first post to a new group, any comment with a link, all Instagram comments

**Example of a good comment:**
> "We tested that exact tracker with Nalla last month! The GPS accuracy on trails was solid, but we noticed the battery drops faster in cold weather. Have you taken her on any longer hikes yet? 🐾"

**Example of a bad comment (never posted):**
> "Great post! For optimal GPS tracking solutions, check our comprehensive guide: dogfoodandfun.com"

---

## How to Run

```bash
# Run all daily scans
claude -p "run all social media scans"

# Run individual agents
claude -p "run facebook group scan"
claude -p "run instagram hashtag scan"
claude -p "post all pending comments"

# Monthly group discovery
claude -p "find new facebook groups to join"

# Check status
claude -p "show engagement activity from last 7 days"
claude -p "show last run status"
```

### Recommended Cron Schedule (crontab)

```bash
# Facebook scan — 8:30 AM daily
30 08 * * * claude -p "run facebook group scan" >> ~/logs/cron_fb.log 2>&1

# Instagram scan — 2:30 PM daily
30 14 * * * claude -p "run instagram hashtag scan" >> ~/logs/cron_ig.log 2>&1

# Post queued comments — 9 PM daily
00 21 * * * claude -p "post all pending comments" >> ~/logs/cron_comments.log 2>&1

# Group scout — 1st of each month
00 10 1 * * claude -p "find new facebook groups to join" >> ~/logs/cron_scout.log 2>&1
```

---

## CLAUDE.md Key Sections

The project root `CLAUDE.md` declares everything the CLI agent needs:

```yaml
# Declares:
# - MCP servers (Claude in Chrome + required tools)
# - Rate limits per platform
# - Agent schedule (cron expressions)
# - State file locations
# - Approval gates (when to pause and ask user)
# - Brand voice reference (Nalla's Dad rules)
# - Data file locations (Excel tracker, templates)
```

---

## Deduplication

All engaged posts are cached in `state/dedup_cache.json` with a 60-day TTL. Before every action:

1. Extract post ID from URL/DOM
2. Check if ID exists in cache for that platform + group/hashtag
3. If yes → skip (log as "already engaged")
4. If no → proceed, add to cache after success

This prevents double-commenting on the same post across runs.

---

## Risks & Mitigations

| Risk | Mitigation |
|---|---|
| Account banned for spam | 5/day hard limits, 30–120 sec random delays, voice validation |
| Repetitive comments detected | Template rotation, phrasing randomization, variety check |
| Posting to wrong group | Screenshot verification, URL validation, manual approval gate |
| Browser session expires mid-run | Automatic logout detection, graceful abort + error log |
| Excel file corrupted | JSON log is source of truth, Excel updated async with backup |
| Links in comment pointing to 404 | URL health check before every post, weekly template audit |

---

## What Needs to Be Built

These are the remaining implementation items (everything above is the plan):

- [ ] `CLAUDE.md` project file
- [ ] `lib/comment_generator.py` — Claude-powered comment drafting with voice prompt
- [ ] `lib/rate_limiter.py` — Enforce daily limits + random timing
- [ ] `lib/deduplication.py` — Check + update dedup_cache.json with 60-day TTL
- [ ] `data/post_templates.json` — 3+ templates per category (GPS, food, health, training)
- [ ] `data/brand_voice_guide.md` — Finalize Nalla's Dad DO/DON'T rules
- [ ] `data/instagram_accounts.csv` — Priority hashtags + accounts
- [ ] `.claude/skills/fb-scanner/SKILL.md`
- [ ] `.claude/skills/ig-scanner/SKILL.md`
- [ ] `.claude/skills/comment-composer/SKILL.md`
- [ ] `.claude/skills/activity-logger/SKILL.md`
- [ ] State files initialized: `dedup_cache.json`, `rate_limit_tracker.json`, `last_run.json`
- [ ] Test run (manual approval mode) before scheduling

---

## Facebook Group Scanning Keywords (Relevance Scoring)

| Score | Signal |
|---|---|
| +0.40 | Post about dog food / recipe / nutrition / ingredients |
| +0.30 | Post about GPS / running with dog / gear / canicross |
| +0.20 | Post is a question (Q&A format) |
| +0.20 | Post mentions specific brands reviewed on site |
| +0.10 | Post has 5–50 comments (engaged but not viral) |
| +0.10 | Post is from last 24 hours (fresh) |
| −0.30 | Post has 100+ comments (too crowded) |
| −0.50 | Post is by a competitor account |

**Minimum to queue: 0.75**

---

## Instagram Hashtag Priority List

```
Tier 1 (scan daily):
#homemadedogfood  #dognutrition  #canicross  #runningwithdog

Tier 2 (scan every 2 days):
#dogfoodrecipes  #healthydogfood  #rawdogfood  #dogrunning

Tier 3 (scan weekly):
#dogwellness  #holisticdog  #dogmom  #dogdad  #activedog
```

---

*Plan version 1.0 — April 2026*
