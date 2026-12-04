"""Tests for tools/media.py: sizes, no EXIF/GPS in outputs, reel built by ffmpeg."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
from PIL import Image
from tools.media import Slide, render_slide, save_clean, slideshow_reel


def _photo_with_gps(path: Path) -> Path:
    img = Image.new("RGB", (1600, 1200), (120, 90, 60))
    exif = Image.Exif()
    exif[0x0110] = "Phone"
    exif.get_ifd(0x8825)[2] = (32.0, 4.0, 0.0)
    img.save(path, "JPEG", exif=exif)
    return path


def test_slide_size_and_no_exif(tmp_path: Path) -> None:
    src = _photo_with_gps(tmp_path / "in.jpg")
    assert Image.open(src).getexif()
    img = render_slide(Slide(src, "Fresh food", "what it costs", "FULL POST", "@dogfoodandfun"))
    assert img.size == (1080, 1350)
    out = save_clean(img, tmp_path / "out" / "slide_1.jpg")
    assert not Image.open(out).getexif()


def test_plain_card_without_photo() -> None:
    assert render_slide(Slide(None, "No photo"), "square").size == (1080, 1080)


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")
def test_slideshow_reel(tmp_path: Path) -> None:
    frames = [
        save_clean(render_slide(Slide(None, f"S{i}"), "story"), tmp_path / f"{i}.jpg")
        for i in (1, 2)
    ]
    out = slideshow_reel(frames, tmp_path / "reel.mp4", seconds_each=0.5)
    assert out.stat().st_size > 1000
