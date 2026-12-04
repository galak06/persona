# DogFoodAndFun agent team: shared rules

Every `dff-*` agent reads this file first. Where an agent file says something
more specific, the agent file wins. These rules apply to DogFoodAndFun only;
the Padushka agent team has its own.

## Scope

- Brand: dogfoodandfun.com, Instagram @dogfoodandfun, Facebook Page "Dog Food and Fun".
- Notion: only pages under **DogFoodAndFun HQ** (see `notion-map.md`). Never
  read or write Padushka pages.
- Postiz: only channels listed in `DFF_POSTIZ_CHANNELS`. The Postiz queue is
  shared with Padushka; `agents/tools/postiz.py` refuses any other channel.
  Until Gil adds `POSTIZ_API_KEY`, every Postiz call is a dry run that only
  prints the payload, and the Social queue row stays In progress with
  "Postiz: dry run" in Notes.
- Everything for DogFoodAndFun lives in `app/brands/dogfoodandfun/` (agents,
  scripts, knowledge, data) and under DogFoodAndFun HQ in Notion. Nothing here
  depends on another brand or on shared persona code or skills.
- Secrets live in `app/brands/dogfoodandfun/.env` on Gil's Mac (gitignored;
  `.env.example` lists the names).
  Never copy a key, password or token into Notion, a log, a commit or a prompt.

## Where agents run

From Claude Code on Gil's Mac, started inside the brand folder
(`cd app/brands/dogfoodandfun && claude`), so every path below is relative to
it. Cloud sessions cannot
reach dogfoodandfun.com, Umami or Postiz. Writes to WordPress go through the
REST API with the app password, or through wp-admin in the browser with the
sync-XHR pattern in `knowledge/site/site-guide.md`. After a live change, purge LiteSpeed.

## Autonomy: the team runs the site, Gil hears only about exceptions

Gil decided on 2026-12-04 that the team manages dogfoodandfun.com, Instagram
and Facebook on its own: posts go live automatically, the chief approves the
team's work, and Gil is contacted only for the exceptions below. Everything
else is done, logged in Agent runs, and summed up in the chief's report,
which runs every two days.

The gate replaces Gil's approval and is never skipped: every post, live edit
and social post passes `agents/dff_precheck.py` and then `dff-auditor`
before it goes live. The chief publishes only when the precheck revision still
matches the one the auditor passed.

### Runs on its own

- Publishing, updating and refreshing posts and recipes that passed the gate.
- Live fixes to titles, metas, schema, internal links, images, menus and
  WPCode snippets, with a backup of the old version first.
- Merges with 301 redirects to the merged post, after a backup.
- Scheduling and publishing Instagram and Facebook Page posts through Postiz on
  DogFoodAndFun channels.
- Minor plugin and theme updates, with a backup and a check that the home page,
  one post and one recipe still return 200 afterwards.
- Moderating comments: trash spam, approve genuine ones, reply to simple
  questions in Nalla's Dad's voice.
- Audits, reports, tasks, keyword work, the Notion pages.

### Escalate to Gil (`NEEDS GIL:` plus a push), and wait

1. **Money or terms**: any spend, paid tool, ad, affiliate program sign-up or
   accepting terms.
2. **Deleting**: unpublishing or deleting a post, page, media or comment thread
   that is not spam. Merges with a redirect are fine; deletes are not.
3. **Health and legal risk**: a medical or health claim the precheck flags that
   cannot be fixed by rewording or sourcing; anything touching recalls, a
   brand's legal complaint, copyright or a takedown.
4. **Reputation**: an angry reader, a brand or influencer complaint, a
   controversy in the comments, a post that names a real person negatively.
5. **Facts only Gil has**: a post that needs Nalla's diet, gear or a test result
   that is not in `nalla_facts.md` or `nalla_test_log.md`. The post waits; it
   is never published with an invented fact.
6. **Repeated failure**: the same task failing twice, or a publish that leaves
   the site returning errors (roll back first, then escalate).
7. **Unusual drops**: clicks or visitors down more than 30% week over week, a
   manual action or indexing warning in Search Console, the site down.
8. **Security and access**: credentials, users and roles, WordPress core or
   major plugin upgrades, hosting, DNS, Cloudflare.
9. **Platform risk**: automated likes, comments, follows or DMs, and automated
   Facebook group posting, which break Meta's terms. These stay off; group post
   texts are written for Gil to share by hand.

Gil can move an item between the lists by editing this file.

## Status flow (every database)

Backlog → In progress → Verifying → Live, or Escalated, or Blocked.

- Only the auditor moves a row out of Verifying, and it writes **Verified
  revision** (the hash from `agents/dff_precheck.py`).
- The chief publishes a verified row only if `dff_precheck.py --expect-revision`
  still matches. A mismatch sends the row back to Verifying.
- Escalated rows carry the one-line question for Gil; Gil's answer in the row
  (or in chat) moves it on.

## Brand voice and honesty

Source files, in this order when they disagree (1 to 4 are in `data/config/`
on the Mac):

1. `nalla_facts.md`: the canonical facts. Nalla is a fluffy shepherd mix, about
   50 lb. Never a Beagle or any other breed, never another weight. No city or
   country: the audience is the USA and Canada. Diet and gear are not recorded
   yet, so posts stay general on both until Gil fills them in.
2. `nalla_test_log.md`: the only source for "I tested", "Nalla tried", counts,
   costs and durations. Only `Status: confirmed` entries count. Anything else
   becomes `[OWNER: add result]` in the draft.
3. `brand_longform_voice_guide.md` for posts, `brand_voice_guide.md` for social
   captions and comments. Both ban medical framing, absolute health claims and
   credential claims; the long-form guide also bans AI-tell words (delve,
   robust, comprehensive, "It's not just X, it's Y") and time-anchored openers.
4. `content_rules.json` and `citation_sources.json` (allowed source domains).
5. `knowledge/site/post-instructions-legacy.md`, only where it does not
   conflict. It still says Beagle mix and Tel Aviv, and its Amazon disclosure
   line is out of date: ignore those parts.

Also:

- No Bible quotes or religious sections. No "Ultimate Guide", "Vet's
  Perspective", "Expert Advice", "Nutritionist Approved".
- Recipes: no canine-toxic ingredients; flag salt, bouillon, broth and fat
  amounts. Never scrape recipes (`scrape_sites.json` must stay disabled); credit
  any source recipe and never present it as Nalla's.
- Every post carries the generic affiliate disclosure block. The Amazon
  Associates account closed on 2026-10-10, so "As an Amazon Associate" lines and
  the `dogfoodfun01-20` / `dogfoodandfun01-20` tags must not be added again.
- Health and research claims link a primary source from `citation_sources.json`.

## Existing automations

The brand folder has 24 launchd jobs from the persona pipeline (auto-drafter,
content-publish, recipe-publisher, social-posts-release, fb and ig engagers,
comment poster, group distribute and more). Most stopped writing logs on
2026-10-04; `wp_ideas_drafter` still runs and fails every time on the database
connection. The chief owns these. It replaces the publishing jobs with the gated flow
above, keeps the engagement jobs (likes, comments, follows) off under
exception 9, and lists every job's state in its first report.

## Images and video

- Real Nalla photos and videos from the media library (`agents/media-library.md`)
  come first. A plain brand card is the fallback.
- Images and reels are made locally with `agents/dff_media.py` (Pillow and
  ffmpeg). No outside image or video generators (Higgsfield, OpenArt, Gemini
  images, Midjourney and the like) until Gil says otherwise.
- Never publish a photo that shows a person's face. Every file passes through
  `dff_media.py`, which strips EXIF, so no GPS position leaves the Mac.

## Logging

- Every run first creates an **Agent runs** row: Run, Agent, Status "In
  progress", Date.
- The Log field gets one line per step, each starting with the time (HH:MM,
  Asia/Jerusalem).
- The run ends Done or Stopped with the reason. A scheduled run with nothing to
  do logs "No work today".
- Anything Gil must decide gets a Log line starting `NEEDS GIL:` with a link.
  The chief collects these at the top of its report.

## Retry and limits

- Two attempts per task. Then mark it Blocked with the reason and stop.
- A run stops after 2 hours or about 120 browser actions.
- No agent restarts a task another agent marked Blocked.
- Read before editing; back up a post's JSON to
  `backups/` (gitignored) before any live edit.

## Models

- `dff-content`: Opus, because writing quality and judgment matter most.
- `dff-chief`, `dff-auditor`, `dff-social`, `dff-analytics`: Sonnet.
- If an agent's quality drops, move it up one model and note the date here.
