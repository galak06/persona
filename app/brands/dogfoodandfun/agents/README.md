# DogFoodAndFun agent team

A dedicated team that runs dogfoodandfun.com, Instagram @dogfoodandfun and the
Dog Food and Fun Facebook Page. Notion (DogFoodAndFun HQ) is the source of
truth. The team works on its own: work goes live after the precheck script and
the auditor pass it, the chief runs every two days, and Gil hears only about
the exceptions in [shared-rules.md](shared-rules.md).

Everything DogFoodAndFun lives in this brand folder; nothing depends on another
brand or on shared persona code.

| Agent | File | Job |
| --- | --- | --- |
| Chief | `.claude/agents/dff-chief.md` | Every two days: picks the work, delegates, publishes what passed, reports |
| Auditor | `.claude/agents/dff-auditor.md` | The gate for every post, fix, image and social post; weekly site scan |
| Content | `.claude/agents/dff-content.md` | Briefs, posts and recipes, refreshes and merges, images; publishes after the gate |
| Social | `.claude/agents/dff-social.md` | Instagram and Facebook posts from real Nalla photos, scheduled via Postiz |
| Analytics | `.claude/agents/dff-analytics.md` | Umami and Search Console numbers; affiliate scans and programs |

Also here: [notion-map.md](notion-map.md) (where each agent reads and writes),
[media-library.md](media-library.md) (the Nalla photo and video index), and
`../knowledge/` (site guide, audits, reports, older plans; see its README).

## Scripts (run from the brand folder)

- `agents/dff_precheck.py`: the deterministic gate (toxic ingredients, banned
  voice and credential claims, wrong Nalla facts, title and meta length,
  disclosure, scraper artifacts, unverified-claim warnings) and the revision
  hash that locks a pass to the exact text reviewed.
- `agents/dff_postiz.py`: drafts, schedules or posts on DogFoodAndFun channels
  only. With no `POSTIZ_API_KEY` it runs dry and only prints the payload.
- `agents/dff_media.py`: carousel slides, reels from slides or real clips, and
  `clean` for single photos. Pillow and ffmpeg only; strips EXIF and GPS.
- `agents/run-chief.sh` and `agents/launchd/com.dogfoodandfun.chief.plist`:
  the chief every 48 hours.

Tests: `python -m pytest agents/tests` (no network).

## Setup on the Mac (once)

1. Copy `.env.example` to `.env` and fill it in. Postiz can wait: until the key
   is there, social runs dry.
2. Copy the photos and videos from the project files' `dogfoodandfun/media/`
   to `data/media/library/`.
3. `brew install ffmpeg` if `ffmpeg -version` fails.
4. Load the chief job (from this folder):
   `sed "s#__BRAND_DIR__#$PWD#g" agents/launchd/com.dogfoodandfun.chief.plist > ~/Library/LaunchAgents/com.dogfoodandfun.chief.plist && launchctl load ~/Library/LaunchAgents/com.dogfoodandfun.chief.plist`

## Running by hand

`cd app/brands/dogfoodandfun && claude`, then "Run the dogfoodandfun cycle"
starts `dff-chief`. Each specialist can also be called directly, for example
"Use dff-auditor to scan dogfoodandfun.com".
