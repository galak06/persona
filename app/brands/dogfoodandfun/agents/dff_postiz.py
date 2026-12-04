#!/usr/bin/env python3
"""Post DogFoodAndFun Instagram and Facebook content through Postiz (`dff-social`).

Reads POSTIZ_API_KEY, POSTIZ_API_URL (optional) and DFF_POSTIZ_CHANNELS from
app/brands/dogfoodandfun/.env. With no key it runs dry: it prints the payload
it would send and touches nothing. Run it only after dff-auditor passed the
post (Verified revision in the Social queue row).

    python agents/dff_postiz.py channels
    python agents/dff_postiz.py post --kind schedule --channel <id> \
        --provider instagram --text caption.txt \
        --image slide-1.jpg --image slide-2.jpg --date 2026-12-08T16:00:00Z
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tools.env import load_env
from tools.postiz import POST_TYPES, SUPPORTED_PROVIDERS, PostizClient, PostizConfig


def _client() -> PostizClient:
    return PostizClient(PostizConfig.from_env(load_env()))


def cmd_channels(_: argparse.Namespace) -> int:
    client = _client()
    if client.config.dry_run:
        print(json.dumps({"dry_run": True, "note": "POSTIZ_API_KEY is not set"}))
        return 0
    allowed = client.config.allowed_channels
    rows = [
        {
            "id": ch.get("id"),
            "name": ch.get("name"),
            "provider": ch.get("providerIdentifier") or ch.get("identifier"),
            "dogfoodandfun": ch.get("id") in allowed,
        }
        for ch in client.channels()
    ]
    print(json.dumps(rows, indent=2, ensure_ascii=False))
    return 0


def cmd_post(args: argparse.Namespace) -> int:
    when = datetime.fromisoformat(args.date.replace("Z", "+00:00")) if args.date else None
    result = _client().create_post(
        channel_id=args.channel,
        provider=args.provider,
        text=Path(args.text).read_text(encoding="utf-8"),
        image_paths=[Path(p) for p in args.image],
        when=when,
        kind=args.kind,
        post_type=args.post_type,
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="DogFoodAndFun Postiz posts")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("channels", help="list Postiz channels and mark dogfoodandfun ones")
    post = sub.add_parser("post", help="create one draft, scheduled or immediate post")
    post.add_argument("--kind", required=True, choices=POST_TYPES)
    post.add_argument("--channel", required=True, help="Postiz integration id")
    post.add_argument("--provider", required=True, choices=SUPPORTED_PROVIDERS)
    post.add_argument("--post-type", default="post", choices=("post", "story"))
    post.add_argument("--text", required=True, help="file holding the caption")
    post.add_argument("--image", action="append", default=[], help="image path, repeatable")
    post.add_argument("--date", default="", help="slot, ISO 8601 UTC (needed for schedule)")
    args = parser.parse_args(argv)
    return cmd_channels(args) if args.cmd == "channels" else cmd_post(args)


if __name__ == "__main__":
    sys.exit(main())
