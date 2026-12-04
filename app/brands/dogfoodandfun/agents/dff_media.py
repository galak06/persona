#!/usr/bin/env python3
"""Make DogFoodAndFun carousel slides and reels locally (`dff-content`, `dff-social`).

    python agents/dff_media.py slides spec.json out_dir/
    python agents/dff_media.py reel-from-slides out.mp4 slide_1.jpg slide_2.jpg ...
    python agents/dff_media.py reel-from-clip in.mp4 out.mp4 --seconds 30
    python agents/dff_media.py clean photo.jpg out.jpg      # strip EXIF/GPS

spec.json: {"size": "portrait", "slides": [{"photo": "path or null",
"headline": "...", "subcopy": "...", "cta": "...", "handle": "@dogfoodandfun"}]}
Pick photos from the media library (agents/media-library.md) before using a
plain card. Never a photo that shows a person's face.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tools.media import Slide, clip_reel, fit, render_slide, save_clean, slideshow_reel


def cmd_slides(args: argparse.Namespace) -> int:
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    out_dir = Path(args.out_dir)
    for i, raw in enumerate(spec["slides"], start=1):
        slide = Slide(
            photo=Path(raw["photo"]) if raw.get("photo") else None,
            headline=raw["headline"],
            subcopy=raw.get("subcopy", ""),
            cta=raw.get("cta", ""),
            handle=raw.get("handle", ""),
        )
        path = save_clean(
            render_slide(slide, spec.get("size", "portrait")), out_dir / f"slide_{i}.jpg"
        )
        print(path)
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="DogFoodAndFun local media")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("slides")
    s.add_argument("spec")
    s.add_argument("out_dir")
    r = sub.add_parser("reel-from-slides")
    r.add_argument("out")
    r.add_argument("slides", nargs="+")
    r.add_argument("--seconds", type=float, default=3.0)
    c = sub.add_parser("reel-from-clip")
    c.add_argument("source")
    c.add_argument("out")
    c.add_argument("--seconds", type=float, default=30.0)
    k = sub.add_parser("clean")
    k.add_argument("photo")
    k.add_argument("out")
    k.add_argument("--size", default="portrait")
    a = p.parse_args(argv)
    if a.cmd == "slides":
        return cmd_slides(a)
    if a.cmd == "reel-from-slides":
        print(slideshow_reel([Path(x) for x in a.slides], Path(a.out), a.seconds))
    elif a.cmd == "reel-from-clip":
        print(clip_reel(Path(a.source), Path(a.out), a.seconds))
    else:
        print(save_clean(fit(Path(a.photo), a.size), Path(a.out)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
