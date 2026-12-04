#!/usr/bin/env bash
# Create or update WordPress posts/pages
# Usage:
#   wp-post.sh create-post <title> <content> [status] [category_ids]
#   wp-post.sh update-post <id> <json_fields>
#   wp-post.sh get-post <id>
#   wp-post.sh list-posts [per_page] [status]
#   wp-post.sh delete-post <id>
#   wp-post.sh create-page <title> <content> [status]
#   wp-post.sh list-categories
#   wp-post.sh list-tags

WP_URL="${WP_URL:-https://dogfoodandfun.com}"
WP_USER="${WP_USER:-claude_user}"
WP_APP_PASSWORD="${WP_APP_PASSWORD:?Set WP_APP_PASSWORD env var}"

AUTH=$(echo -n "${WP_USER}:${WP_APP_PASSWORD}" | base64)
BASE="${WP_URL}/wp-json"

wp_req() {
  local METHOD="$1"
  local URL="$2"
  local BODY="$3"
  if [ -n "$BODY" ]; then
    curl -s -X "$METHOD" \
      -H "Authorization: Basic $AUTH" \
      -H "Content-Type: application/json" \
      -d "$BODY" "$URL"
  else
    curl -s -X "$METHOD" \
      -H "Authorization: Basic $AUTH" "$URL"
  fi
}

CMD="${1:-list-posts}"

case "$CMD" in
  create-post)
    TITLE="$2"
    CONTENT="$3"
    STATUS="${4:-draft}"
    CATS="${5:-}"
    BODY=$(python3 -c "
import json, sys
d = {'title': sys.argv[1], 'content': sys.argv[2], 'status': sys.argv[3]}
if sys.argv[4]:
    d['categories'] = [int(x) for x in sys.argv[4].split(',')]
print(json.dumps(d))
" "$TITLE" "$CONTENT" "$STATUS" "$CATS")
    wp_req POST "${BASE}/wp/v2/posts" "$BODY" | python3 -c "import json,sys; d=json.load(sys.stdin); print('Created post ID:', d.get('id'), '| Status:', d.get('status'), '| Link:', d.get('link',''))"
    ;;
  update-post)
    ID="$2"
    BODY="$3"
    wp_req POST "${BASE}/wp/v2/posts/${ID}" "$BODY" | python3 -c "import json,sys; d=json.load(sys.stdin); print('Updated post ID:', d.get('id'), '| Status:', d.get('status'))"
    ;;
  get-post)
    ID="$2"
    wp_req GET "${BASE}/wp/v2/posts/${ID}" | python3 -c "import json,sys; d=json.load(sys.stdin); print('ID:', d.get('id'), '\nTitle:', d.get('title',{}).get('rendered',''), '\nStatus:', d.get('status'), '\nLink:', d.get('link',''))"
    ;;
  list-posts)
    PER="${2:-10}"
    STATUS="${3:-any}"
    wp_req GET "${BASE}/wp/v2/posts?per_page=${PER}&status=${STATUS}&_fields=id,title,status,date,link" | python3 -c "
import json,sys
posts = json.load(sys.stdin)
for p in posts:
    print(f\"ID:{p['id']} | {p['status']:10} | {p['title']['rendered'][:60]}\")
print(f'\nTotal: {len(posts)}')
"
    ;;
  delete-post)
    ID="$2"
    wp_req DELETE "${BASE}/wp/v2/posts/${ID}?force=true" | python3 -c "import json,sys; d=json.load(sys.stdin); print('Deleted:', d.get('deleted'), 'ID:', d.get('previous',{}).get('id',''))"
    ;;
  create-page)
    TITLE="$2"
    CONTENT="$3"
    STATUS="${4:-draft}"
    BODY=$(python3 -c "import json,sys; print(json.dumps({'title':sys.argv[1],'content':sys.argv[2],'status':sys.argv[3]}))" "$TITLE" "$CONTENT" "$STATUS")
    wp_req POST "${BASE}/wp/v2/pages" "$BODY" | python3 -c "import json,sys; d=json.load(sys.stdin); print('Created page ID:', d.get('id'), '| Link:', d.get('link',''))"
    ;;
  list-categories)
    wp_req GET "${BASE}/wp/v2/categories?per_page=100&_fields=id,name,count,slug" | python3 -c "
import json,sys
cats = json.load(sys.stdin)
for c in cats:
    print(f\"ID:{c['id']:4} | count:{c['count']:4} | {c['slug']:30} | {c['name']}\")
"
    ;;
  list-tags)
    wp_req GET "${BASE}/wp/v2/tags?per_page=100&_fields=id,name,count,slug" | python3 -c "
import json,sys
tags = json.load(sys.stdin)
for t in tags:
    print(f\"ID:{t['id']:4} | count:{t['count']:4} | {t['name']}\")
"
    ;;
  *)
    echo "Unknown command: $CMD"
    exit 1
    ;;
esac
