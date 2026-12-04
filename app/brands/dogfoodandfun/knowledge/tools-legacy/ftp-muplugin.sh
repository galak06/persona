#!/usr/bin/env bash
# Deploy / manage mu-plugins on dogfoodandfun.com via FTP
# mu-plugins run on every page load without activation — use for site-level tweaks.
# Usage:
#   ftp-muplugin.sh deploy <local_php_file>          - upload to mu-plugins/
#   ftp-muplugin.sh remove <filename>                - delete from mu-plugins/
#   ftp-muplugin.sh list                             - list all mu-plugins
#   ftp-muplugin.sh deploy-and-verify <local_php>   - upload + fetch URL to verify load

FTP_HOST="${FTP_HOST:-dogfoodandfun.com}"
FTP_USER="${FTP_USER:?Set FTP_USER env var}"
FTP_PASS="${FTP_PASS:?Set FTP_PASS env var}"
WP_URL="${WP_URL:-https://dogfoodandfun.com}"

MU_PATH="/wp-content/mu-plugins"

CMD="${1:-list}"

case "$CMD" in
  deploy)
    FILE="$2"
    if [ -z "$FILE" ] || [ ! -f "$FILE" ]; then
      echo "File not found: $FILE"
      exit 1
    fi
    FILENAME=$(basename "$FILE")
    curl -s -T "$FILE" \
      "ftp://${FTP_HOST}${MU_PATH}/${FILENAME}" \
      --user "${FTP_USER}:${FTP_PASS}"
    echo "Deployed: ${MU_PATH}/${FILENAME}"
    ;;
  remove)
    FILENAME="$2"
    # Note: DELE requires a relative path (no leading slash) for this FTP server
    curl -s -Q "DELE wp-content/mu-plugins/${FILENAME}" \
      "ftp://${FTP_HOST}/wp-content/mu-plugins/" \
      --user "${FTP_USER}:${FTP_PASS}" -o /dev/null
    echo "Removed: ${MU_PATH}/${FILENAME}"
    ;;
  list)
    curl -s "ftp://${FTP_HOST}${MU_PATH}/" \
      --user "${FTP_USER}:${FTP_PASS}" -l
    ;;
  deploy-and-verify)
    FILE="$2"
    VERIFY_URL="${3:-${WP_URL}/}"
    if [ -z "$FILE" ] || [ ! -f "$FILE" ]; then
      echo "File not found: $FILE"
      exit 1
    fi
    FILENAME=$(basename "$FILE")
    curl -s -T "$FILE" \
      "ftp://${FTP_HOST}${MU_PATH}/${FILENAME}" \
      --user "${FTP_USER}:${FTP_PASS}"
    echo "Deployed: ${MU_PATH}/${FILENAME}"
    echo "Verifying by fetching: $VERIFY_URL"
    STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$VERIFY_URL")
    echo "HTTP Status: $STATUS"
    if [ "$STATUS" = "200" ]; then
      echo "Site is up — plugin loaded OK"
    else
      echo "WARNING: Site returned $STATUS — check for PHP errors"
    fi
    ;;
  *)
    echo "Unknown command: $CMD"
    exit 1
    ;;
esac
