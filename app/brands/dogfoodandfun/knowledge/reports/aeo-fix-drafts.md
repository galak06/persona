# AEO fix drafts — 2026-11-17 (NOT applied; needs owner approval)

## Fix 1 — Amazon disclosure line (correction to the audit)

The audit called the Amazon line stale everywhere. A closer look shows it is two different things:

| Where | Text | Status | Action |
|---|---|---|---|
| Post "2026 Dental Chews…" excerpt and Article JSON-LD `description` | "As an Amazon Associate, I earn from qualifying purchases. We only recommend gear we actually use." | Post-level line. Shows on the blog index card, the homepage card and in llms.txt. | Replace the excerpt and JSON-LD description with a plain summary. Draft below. |
| /affiliate-disclosure/ | Full Amazon Associates Program disclosure | Program disclosure | **Keep unless you confirm no Amazon affiliate links or commissions remain.** |
| /terms-of-service/ | Affiliate and Amazon Associates clause | Legal clause | Same as above. |

Draft replacement excerpt for the dental chews post (owner to confirm the wording):
> Dental chews are only worth it if the dog actually eats them. Here is how raw recalls changed my rotation for Nalla, and what I tested.

Draft replacement JSON-LD `description`: the same text as the excerpt above.

Scope: 1 post (excerpt + JSON-LD). No other posts contain the line in their excerpts (scanned all 78 URLs in llms.txt; the three other hits are the disclosure and terms pages, plus the blog index, which shows the same excerpt as Fix 1).

## Fix 2 — llms.txt

Full draft: reports/llms-txt-draft.md (98 lines).
What changed from the live file:
- Added a short About section (author, tests on Nalla, no health advice). Owner to verify the About wording.
- Added Categories and Policies sections.
- Removed the Amazon sentence from every excerpt (0 left).
- Decoded the `&amp;` entity in the title.

Owner to check before publishing: the About claim "every test is run on Nalla" and the 50 lb figure.

## How it would be applied (after approval only)
1. Post excerpt and JSON-LD: WordPress REST API update on the one post. Read the current content first, change only those two fields, and check the page afterwards.
2. llms.txt: upload the approved file to the site root. Check that robots.txt is unchanged and the file returns 200.

## Also found while scanning
- Python's default user agent (urllib) gets **HTTP 403** from dogfoodandfun.com, while a browser-style user agent gets 200. Probably a Cloudflare rule. Verified AI bots may be affected the same way. Check this in the Cloudflare dashboard (see the audit report, row 1).

## Applied 2026-11-17

- **Fix 1 applied.** Post id 4741 ("2026 Dental Chews…") excerpt updated via the WordPress REST API to the draft wording. Content was not touched. The old line is still in the cached live page (LiteSpeed and Cloudflare HIT) and in the blog index card. A cache-busted render of the post (`?cachecheck=1117`) shows the new excerpt and no Amazon line. The JSON-LD and Twitter description come from the same cached HTML, so they clear when the cache is purged or expires. Purge needed in LiteSpeed (or Cloudflare) for the post and /blog/.
- **Fix 2 NOT applied.** The WordPress REST API cannot write files to the site root, and the brand .env has no FTP or hosting-file credentials. Upload reports/llms-txt-draft.md to the site root as llms.txt, then check that https://dogfoodandfun.com/llms.txt returns 200 with no "Amazon" text.
