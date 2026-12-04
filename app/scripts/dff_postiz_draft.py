#!/usr/bin/env python3
"""Create Postiz DRAFTS for DogFoodAndFun Instagram and Facebook (`dff-social`).

Reads POSTIZ_API_KEY, POSTIZ_API_URL (optional) and DFF_POSTIZ_CHANNELS from
app/brands/dogfoodandfun/.env. Never schedules or publishes: Gil approves the
Social queue row in Notion and schedules in Postiz.

    python scripts/dff_postiz_draft.py channels
    python scripts/dff_postiz_draft.py draft --channel <id> --provider instagram \
        --text caption.txt --image slide-1.jpg --image slide-2.jpg \
        --date 2026-12-08T16:00:00Z
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(APP_ROOT))

from lib.dff_postiz import SUPPORTED_PROVIDERS, PostizClient, PostizConfig
from lib.local_env import load_brand_env

BRAND_DIR = APP_ROOT / "brands" / "dogfoodandfun"


def _client() -> PostizClient:
    return PostizClient(PostizConfig.from_env(load_brand_env(BRAND_DIR)))


def cmd_channels(_: argparse.Namespace) -> int:
    client = _client()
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


def cmd_draft(args: argparse.Namespace) -> int:
    when = datetime.fromisoformat(args.date.replace("Z", "+00:00")) if args.date else None
    result = _client().create_draft(
        channel_id=args.channel,
        provider=args.provider,
        text=Path(args.text).read_text(encoding="utf-8"),
        image_paths=[Path(p) for p in args.image],
        when=when,
    )
    print(json.dumps({"status": "draft_created", "posts": result}, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="DogFoodAndFun Postiz drafts")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("channels", help="list Postiz channels and mark dogfoodandfun ones")
    draft = sub.add_parser("draft", help="create one draft post")
    draft.add_argument("--channel", required=True, help="Postiz integration id")
    draft.add_argument("--provider", required=True, choices=SUPPORTED_PROVIDERS)
    draft.add_argument("--text", required=True, help="file holding the caption")
    draft.add_argument("--image", action="append", default=[], help="image path, repeatable")
    draft.add_argument("--date", default="", help="planned slot, ISO 8601 UTC")
    args = parser.parse_args(argv)
    return cmd_channels(args) if args.cmd == "channels" else cmd_draft(args)


if __name__ == "__main__":
    sys.exit(main())
