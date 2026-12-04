#!/usr/bin/env bash
# WordPress REST API helper for dogfoodandfun.com
# Usage: wp-api.sh <METHOD> <endpoint> [json_body]
# Examples:
#   wp-api.sh GET /wp/v2/posts?per_page=5
#   wp-api.sh POST /wp/v2/posts '{"title":"Hello","status":"draft"}'
#   wp-api.sh GET /wp/v2/categories
#   wp-api.sh GET /wp/v2/pages
#   wp-api.sh GET /wp/v2/users/me

WP_URL="${WP_URL:-https://dogfoodandfun.com}"
WP_USER="${WP_USER:-claude_user}"
WP_APP_PASSWORD="${WP_APP_PASSWORD:?Set WP_APP_PASSWORD env var}"

METHOD="${1:-GET}"
ENDPOINT="${2:-/wp/v2/posts}"
BODY="${3:-}"

BASE_URL="${WP_URL}/wp-json"

AUTH=$(echo -n "${WP_USER}:${WP_APP_PASSWORD}" | base64)

if [ -n "$BODY" ]; then
  curl -s -X "$METHOD" \
    -H "Authorization: Basic $AUTH" \
    -H "Content-Type: application/json" \
    -d "$BODY" \
    "${BASE_URL}${ENDPOINT}"
else
  curl -s -X "$METHOD" \
    -H "Authorization: Basic $AUTH" \
    "${BASE_URL}${ENDPOINT}"
fi
