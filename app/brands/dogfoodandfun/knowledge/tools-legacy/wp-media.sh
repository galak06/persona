#!/usr/bin/env bash
# WordPress Media Library helper
# Usage:
#   wp-media.sh upload <local_file> [alt_text] [caption]
#   wp-media.sh list [per_page]
#   wp-media.sh get <id>
#   wp-media.sh delete <id>

WP_URL="${WP_URL:-https://dogfoodandfun.com}"
WP_USER="${WP_USER:-claude_user}"
WP_APP_PASSWORD="${WP_APP_PASSWORD:?Set WP_APP_PASSWORD env var}"

AUTH=$(echo -n "${WP_USER}:${WP_APP_PASSWORD}" | base64)
BASE="${WP_URL}/wp-json"

CMD="${1:-list}"

case "$CMD" in
  upload)
    FILE="$2"
    ALT="${3:-}"
    CAPTION="${4:-}"
    if [ -z "$FILE" ] || [ ! -f "$FILE" ]; then
      echo "File not found: $FILE"
      exit 1
    fi
    MIME=$(file --mime-type -b "$FILE")
    FILENAME=$(basename "$FILE")
    RESULT=$(curl -s -X POST \
      -H "Authorization: Basic $AUTH" \
      -H "Content-Disposition: attachment; filename=\"${FILENAME}\"" \
      -H "Content-Type: ${MIME}" \
      --data-binary @"$FILE" \
      "${BASE}/wp/v2/media")
    ID=$(echo "$RESULT" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('id','ERROR'))")
    URL=$(echo "$RESULT" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('source_url',''))")
    echo "Uploaded: ID=$ID | URL=$URL"
    # Set alt text if provided
    if [ -n "$ALT" ] && [ "$ID" != "ERROR" ]; then
      curl -s -X POST \
        -H "Authorization: Basic $AUTH" \
        -H "Content-Type: application/json" \
        -d "{\"alt_text\":\"${ALT}\",\"caption\":\"${CAPTION}\"}" \
        "${BASE}/wp/v2/media/${ID}" > /dev/null
      echo "Alt text set: $ALT"
    fi
    ;;
  list)
    PER="${2:-20}"
    curl -s -H "Authorization: Basic $AUTH" \
      "${BASE}/wp/v2/media?per_page=${PER}&_fields=id,title,source_url,date" | \
      python3 -c "
import json,sys
items = json.load(sys.stdin)
for m in items:
    print(f\"ID:{m['id']:6} | {m['source_url']}\")
print(f'\nTotal: {len(items)}')
"
    ;;
  get)
    ID="$2"
    curl -s -H "Authorization: Basic $AUTH" \
      "${BASE}/wp/v2/media/${ID}" | \
      python3 -c "import json,sys; d=json.load(sys.stdin); print('ID:', d.get('id'), '\nURL:', d.get('source_url'), '\nTitle:', d.get('title',{}).get('rendered',''))"
    ;;
  delete)
    ID="$2"
    curl -s -X DELETE \
      -H "Authorization: Basic $AUTH" \
      "${BASE}/wp/v2/media/${ID}?force=true" | \
      python3 -c "import json,sys; d=json.load(sys.stdin); print('Deleted:', d.get('deleted'))"
    ;;
  *)
    echo "Unknown command: $CMD"
    exit 1
    ;;
esac
