#!/usr/bin/env bash
# Build a 1080x1920 (9:16) Instagram/Facebook reel from a source video.
# Usage: make_reel.sh <input.mp4> <output.mp4> [caption text] [max_seconds]
# Landscape sources are letterboxed on black. Caption is optional, shown at the bottom.
# Output is written to a temp file, then moved into place, so a failed run never leaves a broken reel.
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "usage: $0 <input.mp4> <output.mp4> [caption] [max_seconds]" >&2
  exit 2
fi

IN="$1"
OUT="$2"
CAPTION="${3:-}"
MAX_SECONDS="${4:-60}"
FONT="/System/Library/Fonts/Supplemental/Arial.ttf"

[[ -f "$IN" ]] || { echo "input not found: $IN" >&2; exit 1; }
command -v ffmpeg >/dev/null || { echo "ffmpeg not installed" >&2; exit 1; }

# Clamp to 60s so the reel stays well inside Instagram's limits.
DURATION=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
LENGTH=$(python3 -c "print(min(float('$DURATION'), float('$MAX_SECONDS')))")

FILTER="scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1"

if [[ -n "$CAPTION" ]]; then
  TEXTFILE="$(mktemp)"
  printf '%s' "$CAPTION" > "$TEXTFILE"
  FILTER="$FILTER,drawtext=fontfile=${FONT}:textfile=${TEXTFILE}:fontcolor=white:fontsize=56:box=1:boxcolor=black@0.5:boxborderw=24:x=(w-text_w)/2:y=h-h/6:line_spacing=10"
fi

TMP_OUT="$(mktemp "${OUT}.XXXX.mp4")"
trap 'rm -f "$TMP_OUT" "${TEXTFILE:-}"' EXIT

ffmpeg -hide_banner -loglevel error -y -i "$IN" -t "$LENGTH" \
  -vf "$FILTER" \
  -c:v libx264 -preset medium -crf 23 -pix_fmt yuv420p \
  -c:a aac -b:a 128k -movflags +faststart \
  "$TMP_OUT"

mv "$TMP_OUT" "$OUT"
chmod 644 "$OUT"
trap - EXIT
[[ -n "${TEXTFILE:-}" ]] && rm -f "$TEXTFILE"
echo "wrote $OUT ($(python3 -c "print(round(float('$LENGTH'),1))")s)"
