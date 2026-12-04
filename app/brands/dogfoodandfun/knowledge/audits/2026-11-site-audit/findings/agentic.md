# Agent Readiness Audit: https://dogfoodandfun.com/ (2026-11-17)

Category score: 68/100 (manual heuristic, not the Agent-UX script)

Method: curl + python3 html.parser on raw homepage HTML (143 KB). claude-seo runtime and Chromium were not available.
- Lighthouse Agentic Browsing X/N: NOT MEASURED (no PSI runtime). Qualitative estimate: likely passes the basic server-rendered, labelled-landmark checks; no WebMCP, so any WebMCP-dependent audits would not count. Do not read this as a score.
- Agent-UX 0-100 heuristic: unavailable (needs render_page.py). The 68 above is a manual raw-HTML estimate, kept separate from Lighthouse.
- No browser rendering was done, so JS-injected content was not checked. The homepage is LiteSpeed-cached static HTML, so server rendering is likely fine.

## Access policy (robots.txt)
- Training crawlers (GPTBot, Google-Extended, CCBot, etc.): no named group, so they fall under `User-agent: *` = allowed. No explicit decision recorded.
- Search crawlers (OAI-SearchBot, PerplexityBot, Googlebot): allowed via `*`. Sitemap declared: /sitemap_index.xml.
- User-triggered agents (ChatGPT-User, Claude-User, Perplexity-User): allowed via `*`.
- Content-Signal: absent (IETF draft proposal, check date per vendor-matrix.md not re-verified here).
- Cloudflare is the CDN (server: cloudflare); not checked whether its AI-bot managed rules block bots upstream of robots.txt. UA-matrix testing not authorized or run.

## Findings

### P2 (fix soon)
1. `Disallow: /*.json$` in robots.txt
   - Evidence: robots.txt line "Disallow: /*.json$" applies to all agents.
   - Impact: any future /ai-catalog.json, /.well-known/*.json or JSON manifest would be blocked for crawlers that honor it. /wp-json/ itself still returns 200 application/json and is not matched (no .json suffix).
   - Fix: add `Allow: /.well-known/` and `Allow: /ai-catalog.json` before adding such files, or narrow the rule.
2. Newsletter email input has no accessible name
   - Evidence: `<input type="email" name="email" placeholder="your@email.com" required>`; no label, aria-label or id seen.
   - Impact: placeholder-only fields are weak for accessibility-tree agents.
   - Fix: add `aria-label="Email address"` or a visible `<label>`, and a name on the submit button.
3. No explicit AI crawler policy
   - Evidence: only a `*` group, no per-bot groups, no Content-Signal.
   - Fix: decide training vs search vs user-agent access separately and write named groups (the owner's choice; no traffic or citation effect is promised).

### P3 (polish)
4. Two links with accessible name only from an image
   - Evidence: 2 `<a>` elements to "/" with no text (the Astra logo link and the schema.org itemprop home link).
   - Note: the custom-logo link contains an img; all 4 images have alt. Check that the logo alt is non-empty; the second link may be a hidden duplicate.
   - Fix: add `aria-label="Dog Food & Fun home"` where text is empty.
5. Duplicate header/nav landmarks
   - Evidence: 2 `<header>`, 2 `<nav>` (desktop and mobile). Both have distinct aria-labels ("Primary Site Navigation", "Site Navigation: Primary Menu"), which is acceptable. Better to make the labels clearly different, or hide the inactive one from the a11y tree.
6. `<title>` has an HTML-entity oddity and a repeated brand
   - Evidence: "Home | Dog Food &#038; Fun - Dog Food &amp; Fun". The brand appears twice.
   - Fix: set a cleaner SEO title template (overlaps the on-page SEO category).

### Opportunities (not defects)
7. Markdown delivery: absent
   - Evidence: `Accept: text/markdown` on / returns 200 text/html. No .md variants checked beyond that.
   - Option: serve Markdown via content negotiation (Cloudflare "Markdown for Agents" or a WP plugin).
8. ai-catalog.json (draft proposal): 404 at /ai-catalog.json and /.well-known/ai-catalog.json. Optional.
9. WebMCP (draft/proposal): no `navigator.modelContext` or WebMCP markup found. Optional; the newsletter form is the only candidate action.
10. Other /.well-known: mcp, api-catalog, security.txt, http-message-signatures-directory all 404. security.txt is a cheap, standard add (RFC 9116). Web Bot Auth is a draft and not needed for a publisher.

## Passing
- llms.txt: present (200 text/plain). It has an H1, a blockquote summary, About, Categories, Policies and a Posts list with links and descriptions. It is well formed. Weak points: the post list looks like a recent-post feed that copies truncated excerpts, and the description of the first post ("We only recommend gear we actually use.") is generic. llms.txt is a community proposal, not a standard.
- Semantic structure: lang=en-US, 1 `<main>`, 1 `<footer>`, 1 `<h1>`, 6 `<h2>`, 11 `<h3>`, 2 labelled `<nav>`, 0 images missing alt, `meta robots: index, follow`, viewport set.
- Structured data: 1 JSON-LD block on the homepage.
- Machine-readable surface: WP REST API advertised via Link header (rel api.w.org) and /wp-json/ returns 200. Sitemap index is linked in robots.txt. sitemap.xml 301-redirects.
- Security headers present (HSTS preload, nosniff, referrer-policy). No bot-blocking observed for a plain curl with a browser UA.
- Link text: no "click here" or "read more" style generic anchors found on the homepage (32 `<a>`, 2 empty-text as above).

## Score rationale (68/100)
Good: server-rendered HTML, solid landmarks and alt text, working llms.txt, REST API, sitemap, JSON-LD. Deductions: no explicit AI access policy or Content-Signal, a broad `*.json` Disallow that would block future discovery files, an unlabeled form input, and no Markdown, WebMCP or well-known discovery documents (the last three are opportunities, with small weight).

## Standards-status notes (checked 2026-11-17 from memory, vendor-matrix.md not re-read)
- WebMCP, Content-Signal, ai-catalog.json, Web Bot Auth: drafts/proposals; verify current status against vendor-matrix.md before acting.
- llms.txt: community convention, not adopted as a standard by major search engines.

## Not checked
Rendered a11y tree, other page types (post, category), Cloudflare bot-fight settings, per-bot UA responses, PSI/Lighthouse.
