"""DogFoodAndFun images and reels, made locally with Pillow and ffmpeg.

No outside image or video generators: real Nalla photos from the media library
come first, and a slide is a photo (or a plain brand-colour card) with text on
it. Every output is re-encoded, which drops EXIF, so no GPS position from the
original photo ever reaches the site or Instagram.
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

SIZES = {"square": (1080, 1080), "portrait": (1080, 1350), "story": (1080, 1920)}
BRAND_DARK = (33, 37, 41)
BRAND_ACCENT = (240, 140, 40)
_FONT_CANDIDATES = (
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
)


def font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in _FONT_CANDIDATES:
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default(size)


def fit(photo: Path | None, size: str = "portrait") -> Image.Image:
    """Crop a photo to the target size, honouring its rotation. None → brand card."""
    w, h = SIZES[size]
    if photo is None:
        return Image.new("RGB", (w, h), BRAND_DARK)
    with Image.open(photo) as src:
        img = ImageOps.exif_transpose(src).convert("RGB")
    return ImageOps.fit(img, (w, h), Image.Resampling.LANCZOS, centering=(0.5, 0.4))


def _wrap(draw: ImageDraw.ImageDraw, text: str, fnt, width: int) -> list[str]:
    lines: list[str] = []
    for word in text.split():
        trial = f"{lines[-1]} {word}" if lines else word
        if lines and draw.textlength(trial, font=fnt) <= width:
            lines[-1] = trial
        else:
            lines.append(word)
    return lines


@dataclass(frozen=True)
class Slide:
    photo: Path | None
    headline: str
    subcopy: str = ""
    cta: str = ""
    handle: str = ""


def render_slide(slide: Slide, size: str = "portrait") -> Image.Image:
    img = fit(slide.photo, size)
    w, h = img.size
    shade = Image.new("L", (1, 256))
    for y in range(256):
        shade.putpixel((0, y), max(0, int((y - 96) * 1.4)))
    overlay = Image.new("RGB", (w, h), (0, 0, 0))
    img = Image.composite(overlay, img, shade.resize((w, h)))
    draw = ImageDraw.Draw(img)
    pad = 72
    head_font, sub_font = font(84), font(44)
    head = _wrap(draw, slide.headline.upper(), head_font, w - 2 * pad)
    sub = _wrap(draw, slide.subcopy, sub_font, w - 2 * pad) if slide.subcopy else []
    y = h - pad - (120 if slide.cta else 0) - len(sub) * 56 - len(head) * 96
    for line in head:
        draw.text((pad, y), line, font=head_font, fill="white")
        y += 96
    y += 8
    for line in sub:
        draw.text((pad, y), line, font=sub_font, fill=(235, 235, 235))
        y += 56
    if slide.cta:
        draw.rectangle((0, h - 110, w, h), fill=BRAND_ACCENT)
        cta_font = font(40)
        tw = draw.textlength(slide.cta, font=cta_font)
        draw.text(((w - tw) / 2, h - 82), slide.cta, font=cta_font, fill="white")
    if slide.handle:
        hf = font(36)
        tw = draw.textlength(slide.handle, font=hf)
        draw.rounded_rectangle(
            (w - tw - pad - 24, pad - 12, w - pad + 24, pad + 52), 18, fill=BRAND_DARK
        )
        draw.text((w - tw - pad, pad), slide.handle, font=hf, fill="white")
    return img


def save_clean(img: Image.Image, out: Path) -> Path:
    """Write a JPEG with no EXIF (no GPS, no camera data)."""
    out.parent.mkdir(parents=True, exist_ok=True)
    clean = Image.new("RGB", img.size)
    clean.paste(img.convert("RGB"))
    clean.save(out, "JPEG", quality=90, optimize=True)
    return out


def _ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if not exe:
        raise RuntimeError("ffmpeg is not installed (brew install ffmpeg)")
    return exe


def slideshow_reel(slides: list[Path], out: Path, seconds_each: float = 3.0) -> Path:
    """Turn rendered 1080x1920 frames into a silent vertical reel, with no metadata."""
    with tempfile.TemporaryDirectory() as tmp:
        listing = Path(tmp) / "list.txt"
        rows = [f"file '{p.resolve()}'\nduration {seconds_each}" for p in slides]
        listing.write_text("\n".join(rows) + f"\nfile '{slides[-1].resolve()}'\n")
        _run(
            [
                _ffmpeg(),
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(listing),
                "-vf",
                "scale=1080:1920:force_original_aspect_ratio=decrease,"
                "pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-map_metadata",
                "-1",
                "-movflags",
                "+faststart",
                str(out),
            ]
        )
    return out


def clip_reel(source: Path, out: Path, max_seconds: float = 30.0) -> Path:
    """Fit a real video to 1080x1920, cap its length, drop metadata (incl. location)."""
    _run(
        [
            _ffmpeg(),
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(source),
            "-t",
            str(max_seconds),
            "-vf",
            "scale=1080:1920:force_original_aspect_ratio=decrease,"
            "pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1",
            "-c:v",
            "libx264",
            "-crf",
            "23",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-map_metadata",
            "-1",
            "-movflags",
            "+faststart",
            str(out),
        ]
    )
    return out


def _run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)
