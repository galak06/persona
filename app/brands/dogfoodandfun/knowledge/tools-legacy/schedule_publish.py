"""Schedule one draft on WordPress 24h ahead. Usage: schedule_publish.py <draft.md> [--dry-run]

Run with ~/Projects/persona/app/.venv/bin/python. Facebook/Instagram are scheduled
separately through the Postiz tools using the URLs in the printed record.
"""
import html
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import markdown
import requests

ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = Path.home() / "Projects/persona/app/brands/dogfoodandfun/.env"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
SURERANK = "/wp-json/surerank/v1/post/settings"


def parse(path: Path) -> tuple[dict, str]:
    _, front, rest = path.read_text().split("---\n", 2)
    meta = {k: v.strip().strip('"') for k, v in re.findall(r"^(\w+): (.*)$", front, re.M)}
    body = re.split(r"^## (?:Social copy|Sources used|Self-check)", rest, flags=re.M)[0]
    body = re.sub(r"\n---\s*$", "", body.strip()).strip()
    body = re.sub(r"\A# .*\n+", "", body)  # WordPress prints the title itself
    for key in ("title", "slug", "category", "tags", "excerpt", "seo_title", "meta_description", "hero_image"):
        assert meta.get(key), f"front matter is missing {key}"
    assert meta.get("status") == "Drafted", f"status is {meta.get('status')!r}, not Drafted"
    assert "[OWNER" not in body, "draft still has an [OWNER] gap"
    if not body.startswith("<div"):
        body = markdown.markdown(body, extensions=["tables"])
    return meta, body


def main() -> None:
    draft = Path(sys.argv[1]).resolve()
    meta, body = parse(draft)
    record = draft.with_name(f"{draft.stem}-published.json")
    assert not record.exists(), f"already handled: {record.name}"
    folder = ROOT / Path(meta["hero_image"]).parent
    images = [ROOT / meta["hero_image"]] + [folder / f"slide_{i}.jpg" for i in range(1, 5)]
    for image in images:
        assert image.is_file(), f"missing image {image}"

    env = dict(l.split("=", 1) for l in ENV_FILE.read_text().splitlines() if "=" in l and not l.startswith("#"))
    env = {k.strip(): v.strip().strip("\"'") for k, v in env.items()}
    http = requests.Session()
    http.auth = (env["WP_USER"], env["WP_APP_PASSWORD"])
    http.headers["User-Agent"] = UA

    def api(method: str, route: str, **kwargs):
        response = http.request(method, env["WP_URL"].rstrip("/") + route, timeout=60, **kwargs)
        response.raise_for_status()
        return response.json()

    def term(kind: str, name: str, create: bool) -> int:
        # WP stores "&" as "&amp;", so searching categories by name misses them
        query = {"per_page": 100} if kind == "categories" else {"per_page": 100, "search": name}
        for found in api("GET", f"/wp-json/wp/v2/{kind}", params=query):
            if html.unescape(found["name"]).lower() == name.lower():
                return found["id"]
        assert create, f"unknown {kind}: {name}"
        return api("POST", f"/wp-json/wp/v2/{kind}", json={"name": name})["id"]

    api("GET", "/wp-json/wp/v2/users/me")
    existing = api("GET", "/wp-json/wp/v2/posts", params={"slug": meta["slug"], "status": "publish,future,draft,pending,private"})
    assert not existing, f"slug already used by post {existing[0]['id']}"
    category = term("categories", meta["category"], create=False)
    tags = [t.strip() for t in meta["tags"].strip("[]").split(",")]
    when = datetime.now(timezone.utc).replace(microsecond=0) + timedelta(hours=24)

    if "--dry-run" in sys.argv:
        print(json.dumps({"ok": True, "slug": meta["slug"], "category": category, "tags": tags,
                          "would_publish_utc": when.isoformat(), "html_chars": len(body)}, indent=1))
        return

    # shortcut: a failure after this point can leave unused media behind; delete it in WP admin
    uploads = []
    for n, image in enumerate(images):
        name = f"{meta['slug']}{'' if n == 0 else f'-slide-{n}'}.jpg"
        media = api("POST", "/wp-json/wp/v2/media", data=image.read_bytes(),
                    headers={"Content-Type": "image/jpeg", "Content-Disposition": f'attachment; filename="{name}"'})
        api("POST", f"/wp-json/wp/v2/media/{media['id']}", json={"alt_text": meta["title"]})
        uploads.append(media)
    hero, slides = uploads[0], uploads[1:]

    post = api("POST", "/wp-json/wp/v2/posts", json={
        "title": meta["title"], "slug": meta["slug"], "excerpt": meta["excerpt"],
        "content": body.replace("{{HERO_URL}}", hero["source_url"]),
        "status": "future", "date_gmt": when.strftime("%Y-%m-%dT%H:%M:%S"),
        "categories": [category], "tags": [term("tags", t, create=True) for t in tags],
        "featured_media": hero["id"],
        "meta": {"fifu_image_url": hero["source_url"], "fifu_image_alt": meta["title"]}})
    result = {"post_id": post["id"], "status": post["status"], "link": f"{env['WP_URL'].rstrip('/')}/{meta['slug']}/",
              "publish_utc": when.isoformat(), "social_utc": (when + timedelta(minutes=30)).isoformat(),
              "slides": [s["source_url"] for s in slides], "seo_set": False}
    record.write_text(json.dumps(result, indent=1))  # written before SEO so a rerun cannot duplicate the post

    seo = api("GET", SURERANK, params={"post_id": post["id"], "post_type": "post"})["data"]
    seo.update(page_title=meta["seo_title"], page_description=meta["meta_description"],
               focus_keyword=meta.get("target_query", ""))
    result["seo_set"] = bool(api("POST", SURERANK, json={"post_id": post["id"], "post_type": "post", "metaData": seo}).get("success"))
    record.write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
