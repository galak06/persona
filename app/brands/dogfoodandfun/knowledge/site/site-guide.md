# dogfoodandfun.com — Claude Project

WordPress site for dog food reviews and fun dog content.
**Stack**: WordPress + Astra theme + Elementor page builder
**Host**: Hostinger (shared hosting)
**URL**: https://dogfoodandfun.com

---

## Credentials (in `.claude/settings.local.json`)

| Access     | Details                                          |
|------------|--------------------------------------------------|
| WP REST API| `claude_user` + app password (env: `WP_APP_PASSWORD`) |
| FTP        | FTP_USER @ FTP_HOST (values in the brand .env)    |
| FTP Pass   | env: `FTP_PASS`                                  |
| N8N        | N8N_URL (env: `N8N_URL`, `N8N_API_KEY`) |

**Never hardcode credentials in scripts or commits.**

---

## Network Constraints (Cowork / Sandbox sessions)

**TL;DR: curl and FTP are blocked from Cowork sandbox. Use browser (Claude in Chrome) for all writes.**

| Method | From Cowork sandbox | From local machine |
|--------|--------------------|--------------------|
| curl → dogfoodandfun.com | ❌ Proxy blocks all TCP | ✅ Works after .htaccess fix |
| FTP | ❌ SOCKS5 proxy blocks | ✅ Works |
| Browser (Claude in Chrome) | ✅ | ✅ |
| WebFetch (GET only) | ✅ | ✅ |

### Preferred pattern in Cowork sessions: Sync XHR from wp-admin

Navigate to `https://dogfoodandfun.com/wp-admin/`, then use synchronous XHR with the nonce:

```javascript
// GET
const nonce = window.wpApiSettings?.nonce;
const xhr = new XMLHttpRequest();
xhr.open('GET', '/wp-json/wp/v2/pages/ID?context=edit', false);
xhr.setRequestHeader('X-WP-Nonce', nonce);
xhr.send();
const data = JSON.parse(xhr.responseText);

// POST (update)
const xhr2 = new XMLHttpRequest();
xhr2.open('POST', '/wp-json/wp/v2/pages/ID', false);
xhr2.setRequestHeader('X-WP-Nonce', nonce);
xhr2.setRequestHeader('Content-Type', 'application/json');
xhr2.send(JSON.stringify({ meta: { '_elementor_data': newJsonString } }));
```

**Key facts:**
- `_elementor_data` is REST-accessible (with `context=edit` + nonce auth) — no special plugin needed
- After updating `_elementor_data`, flush both caches:
  1. Elementor: `Elementor → Tools → Clear Files & Data` (click the button via JS)
  2. LiteSpeed: click "Purge All" in the admin bar → redirects back with "Purged all caches successfully"
- Avoid async/await and fetch() in browser JS — use synchronous XHR only (avoids Chrome extension conflicts)
- Do NOT fight the Elementor editor UI — always use the REST API + JS approach above

### .htaccess fix (one-time, do in Hostinger hPanel)

Apache strips `Authorization: Basic` headers by default. Without this fix, curl calls using Basic Auth will fail even from local machine. Add these two lines immediately after `RewriteEngine On` in `.htaccess`:

```
RewriteCond %{HTTP:Authorization} ^(.*)
RewriteRule .* - [e=HTTP_AUTHORIZATION:%1]
```

After this, the bash tools below work from **local machine**. They still won't work from Cowork sandbox (proxy blocks TCP).

---

## Tools (in `tools/`)

All tools use env vars from `.claude/settings.local.json` automatically.
**Note: These only work from local machine after the .htaccess fix above. They are blocked in Cowork sandbox.**

### `tools/wp-api.sh` — Raw REST API calls
```bash
bash tools/wp-api.sh GET /wp/v2/posts?per_page=5
bash tools/wp-api.sh POST /wp/v2/posts '{"title":"Test","status":"draft"}'
bash tools/wp-api.sh GET /wp/v2/users/me
```

### `tools/wp-post.sh` — Post & page management
```bash
bash tools/wp-post.sh list-posts [per_page] [status]
bash tools/wp-post.sh create-post "Title" "Content HTML" [draft|publish] [cat_ids]
bash tools/wp-post.sh update-post <id> '{"status":"publish"}'
bash tools/wp-post.sh delete-post <id>
bash tools/wp-post.sh list-categories
bash tools/wp-post.sh list-tags
bash tools/wp-post.sh create-page "Title" "Content"
```

### `tools/wp-media.sh` — Media library
```bash
bash tools/wp-media.sh upload /path/to/image.jpg "Alt text" "Caption"
bash tools/wp-media.sh list [per_page]
bash tools/wp-media.sh get <id>
bash tools/wp-media.sh delete <id>
```

### `tools/wp-settings.sh` — Site settings, Astra & plugins
```bash
bash tools/wp-settings.sh get-site-settings
bash tools/wp-settings.sh get-astra-options [key_filter]
bash tools/wp-settings.sh set-astra-option <key> <value>
bash tools/wp-settings.sh get-plugins
bash tools/wp-settings.sh get-themes
```

### `tools/ftp.sh` — Raw FTP operations
```bash
bash tools/ftp.sh ls [/path]
bash tools/ftp.sh upload /local/file.php /remote/path/file.php
bash tools/ftp.sh download /remote/file.php /local/file.php
bash tools/ftp.sh delete /remote/file.php
```

### `tools/ftp-muplugin.sh` — Deploy mu-plugins (runs without activation)
```bash
bash tools/ftp-muplugin.sh list
bash tools/ftp-muplugin.sh deploy /tmp/my-fix.php
bash tools/ftp-muplugin.sh remove my-fix.php
bash tools/ftp-muplugin.sh deploy-and-verify /tmp/my-fix.php
```

---

## mu-plugins Pattern

For one-off PHP fixes or data operations that can't be done via REST API:
1. Write PHP to `/tmp/<name>.php`
2. Deploy: `bash tools/ftp-muplugin.sh deploy /tmp/<name>.php`
3. Verify site is up: check HTTP 200
4. Trigger via URL param if needed: `curl https://dogfoodandfun.com/?_trigger=1`
5. **Always clean up**: `bash tools/ftp-muplugin.sh remove <name>.php`

---

## WordPress REST API Quick Reference

| Resource        | Endpoint                          |
|----------------|-----------------------------------|
| Posts           | `/wp/v2/posts`                    |
| Pages           | `/wp/v2/pages`                    |
| Media           | `/wp/v2/media`                    |
| Categories      | `/wp/v2/categories`               |
| Tags            | `/wp/v2/tags`                     |
| Users           | `/wp/v2/users`                    |
| Site settings   | `/wp/v2/settings`                 |
| Plugins         | `/wp/v2/plugins`                  |
| Themes          | `/wp/v2/themes`                   |
| Elementor data  | `/elementor/v1/` (if enabled)     |

Auth: `Authorization: Basic base64(user:app_password)`

---

## FTP Structure

```
dogfoodandfun.com/
├── wp-content/
│   ├── mu-plugins/      ← drop PHP here for instant effect (no activation)
│   ├── themes/
│   │   └── astra/
│   ├── plugins/
│   └── uploads/
├── wp-config.php
└── public_html/         ← may alias to root on Hostinger
```

---

## Rules

1. **Read before editing** — always fetch current post/page content before updating
2. **Draft before publish** — create as `draft`, review, then publish
3. **Clean up mu-plugins** — never leave temporary PHP files deployed
4. **Test after deploy** — verify HTTP 200 after any FTP operation
5. **Minimal scope** — change only what's needed, don't touch unrelated settings
6. **Site is production** — treat all changes as live; no staging environment

---

## Content Guidelines (dogfoodandfun.com voice)

- Author persona: software engineer and dog owner (NOT a veterinarian or nutritionist)
- Tone: practical, honest, slightly humorous
- No Bible quotes or religious references
- Include affiliate disclosures where applicable
- Post structure: intro, comparison table (if reviewing products), body, FAQ section
- Target word count: 1400–1800 words for review posts
