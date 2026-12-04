# Affiliate link scan — dogfoodandfun.com — 2026-11-17

Read-only. GET requests to every URL in the post, page, category and tag sitemaps, with a browser-style User-Agent.

| Check | Result |
|---|---|
| Pages checked (post + page sitemaps) | 145 for redirect-style links; 252 with content for Amazon links |
| Amazon links (href or src) on any page | **0** |
| Redirect-style links (/go/, tag=, beacons, linktree, amzn) | **0** |
| Pages with the text "Amazon Associate" | 2: /affiliate-disclosure/ and /terms-of-service/ (program disclosure, kept on purpose) |

Notes
- The scan reads rendered HTML. It does not read the blog index or the homepage cards, which can still show the old excerpt in cache until it expires.
- A private-memory answer from Claude said Amazon links remain on the site. This scan does not support that. Treat the memory claim as stale unless the owner can point to a live link.
