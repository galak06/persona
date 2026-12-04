# DogFoodAndFun agent team

A dedicated team that runs dogfoodandfun.com, Instagram @dogfoodandfun and the
Dog Food and Fun Facebook Page day to day. Notion (DogFoodAndFun HQ) is the
source of truth; Gil approves anything that goes live there.

| Agent | File | Job |
| --- | --- | --- |
| Chief | `.claude/agents/dff-chief.md` | Picks the week's work, delegates, applies approved items, writes the report |
| Auditor | `.claude/agents/dff-auditor.md` | Weekly site scan and the draft gate for every post and social post |
| Content | `.claude/agents/dff-content.md` | Briefs, new posts and recipes, refreshes and merges, as WordPress drafts |
| Social | `.claude/agents/dff-social.md` | Instagram and Facebook posts as Postiz drafts; Facebook group texts for Gil |
| Analytics | `.claude/agents/dff-analytics.md` | Weekly Umami and Search Console report; affiliate scans and programs |

Rules every agent follows: [shared-rules.md](shared-rules.md).
Where each agent reads and writes in Notion: [notion-map.md](notion-map.md).

## Scripts

- `app/scripts/dff_precheck.py`: deterministic draft gate (toxic ingredients,
  banned voice and credential claims, title and meta length, disclosure,
  scraper artifacts, unverified-claim warnings) and the revision hash that
  locks an approval to the exact text reviewed.
- `app/scripts/dff_postiz_draft.py`: creates Postiz drafts on DogFoodAndFun
  channels only. It cannot schedule or publish.

## Setup on the Mac (once)

Add to `app/brands/dogfoodandfun/.env` (gitignored):

```
POSTIZ_API_KEY=            # Postiz → Settings → Developers → Public API
POSTIZ_API_URL=            # blank for Postiz cloud, or https://<host>/api/public/v1
DFF_POSTIZ_CHANNELS=       # comma-separated dogfoodandfun channel ids
```

Then `python app/scripts/dff_postiz_draft.py channels` lists every Postiz
channel and marks which ones are on the allowlist.

## Running

From the persona repo in Claude Code: "Run the dogfoodandfun week" starts
`dff-chief`. Each specialist can also be called directly, for example "Use
dff-auditor to scan dogfoodandfun.com".
