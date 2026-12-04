#!/usr/bin/env python3
"""CLI for the DogFoodAndFun draft gate (`lib.dff_precheck`).

Run by the `dff-auditor` agent before it reads a draft itself, and by the
`dff-chief` right before applying an approved change (the revision must still
match the "Verified revision" stored in Notion).

Input is either a WordPress REST post JSON (as returned by
`/wp/v2/posts/<id>?context=edit`) or a plain HTML file:

    python scripts/dff_precheck.py --wp-json post.json
    python scripts/dff_precheck.py --html draft.html --title "..." --meta "..."
    python scripts/dff_precheck.py --wp-json post.json --expect-revision 1a2b3c4d5e6f7a8b

Prints one JSON object. Exit code 0 = pass, 1 = fail, 2 = revision mismatch.
Read-only: it never calls WordPress.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lib.dff_precheck import precheck


def _field(post: dict, key: str) -> str:
    """WP returns {'raw': ..., 'rendered': ...} with context=edit; prefer raw."""
    value = post.get(key, "")
    if isinstance(value, dict):
        return str(value.get("raw") or value.get("rendered") or "")
    return str(value or "")


def _meta_from_wp(post: dict) -> str:
    meta = post.get("meta") or {}
    for key in ("surerank_description", "_surerank_description", "description"):
        if isinstance(meta, dict) and meta.get(key):
            return str(meta[key])
    return _field(post, "excerpt")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--wp-json", type=Path, help="WordPress post JSON file")
    src.add_argument("--html", type=Path, help="post body HTML file")
    parser.add_argument("--title", default="")
    parser.add_argument("--meta", default="", help="meta description")
    parser.add_argument("--expect-revision", default="", help="fail with exit 2 on mismatch")
    args = parser.parse_args(argv)

    if args.wp_json:
        post = json.loads(args.wp_json.read_text(encoding="utf-8"))
        title = args.title or _field(post, "title")
        content = _field(post, "content")
        meta = args.meta or _meta_from_wp(post)
    else:
        title, content, meta = args.title, args.html.read_text(encoding="utf-8"), args.meta

    result = precheck(title, content, meta)
    out = result.as_dict()
    if args.expect_revision and args.expect_revision != result.revision:
        out["status"] = "revision_mismatch"
        out["expected_revision"] = args.expect_revision
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 2
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0 if result.passed else 1


if __name__ == "__main__":
    sys.exit(main())
