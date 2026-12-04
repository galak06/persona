#!/usr/bin/env bash
# Read and update WordPress site settings, Astra theme options, Elementor settings
# Usage:
#   wp-settings.sh get-site-settings
#   wp-settings.sh get-astra-options [key_filter]
#   wp-settings.sh set-astra-option <key> <value_json>
#   wp-settings.sh get-elementor-settings
#   wp-settings.sh get-plugins
#   wp-settings.sh get-themes

WP_URL="${WP_URL:-https://dogfoodandfun.com}"
WP_USER="${WP_USER:-claude_user}"
WP_APP_PASSWORD="${WP_APP_PASSWORD:?Set WP_APP_PASSWORD env var}"

AUTH=$(echo -n "${WP_USER}:${WP_APP_PASSWORD}" | base64)
BASE="${WP_URL}/wp-json"

CMD="${1:-get-site-settings}"

case "$CMD" in
  get-site-settings)
    curl -s -H "Authorization: Basic $AUTH" "${BASE}/wp/v2/settings" | python3 -m json.tool
    ;;
  get-astra-options)
    FILTER="${2:-}"
    # Deploy a temporary mu-plugin to dump Astra options
    PHP=$(cat <<'PHPEOF'
<?php
add_action('wp_loaded', function() {
    if (!isset($_GET['_astra_dump'])) return;
    $opts = get_option('astra-settings', []);
    header('Content-Type: application/json');
    echo json_encode($opts, JSON_PRETTY_PRINT);
    exit;
});
PHPEOF
)
    echo "$PHP" > /tmp/astra-dump-tmp.php
    curl -s -T /tmp/astra-dump-tmp.php \
      "ftp://${FTP_HOST:-dogfoodandfun.com}/wp-content/mu-plugins/astra-dump-tmp.php" \
      --user "${FTP_USER}:${FTP_PASS}"
    sleep 1
    RESULT=$(curl -s "${WP_URL}/?_astra_dump=1")
    # Cleanup
    curl -s -Q "DELE /wp-content/mu-plugins/astra-dump-tmp.php" \
      "ftp://${FTP_HOST:-dogfoodandfun.com}/wp-content/mu-plugins/" \
      --user "${FTP_USER}:${FTP_PASS}" -o /dev/null
    if [ -n "$FILTER" ]; then
      echo "$RESULT" | python3 -c "
import json, sys
d = json.load(sys.stdin)
f = sys.argv[1]
matches = {k: v for k, v in d.items() if f in k}
print(json.dumps(matches, indent=2))
" "$FILTER"
    else
      echo "$RESULT"
    fi
    ;;
  set-astra-option)
    KEY="$2"
    VALUE="$3"
    # Use REST API if Astra exposes it, otherwise via mu-plugin
    echo "Setting Astra option: $KEY = $VALUE"
    PHP=$(python3 -c "
import sys
key = sys.argv[1]
val = sys.argv[2]
print(f'''<?php
add_action(\"wp_loaded\", function() {{
    if (!isset(\$_GET[\"_astra_set\"])) return;
    \$opts = get_option(\"astra-settings\", []);
    \$opts[\"{key}\"] = json_decode(\"{val}\", true) ?? \"{val}\";
    update_option(\"astra-settings\", \$opts);
    echo \"OK: {key} updated\";
    exit;
}});''')
" "$KEY" "$VALUE")
    echo "$PHP" > /tmp/astra-set-tmp.php
    curl -s -T /tmp/astra-set-tmp.php \
      "ftp://${FTP_HOST:-dogfoodandfun.com}/wp-content/mu-plugins/astra-set-tmp.php" \
      --user "${FTP_USER}:${FTP_PASS}"
    sleep 1
    curl -s "${WP_URL}/?_astra_set=1"
    curl -s -Q "DELE /wp-content/mu-plugins/astra-set-tmp.php" \
      "ftp://${FTP_HOST:-dogfoodandfun.com}/wp-content/mu-plugins/" \
      --user "${FTP_USER}:${FTP_PASS}" -o /dev/null
    ;;
  get-plugins)
    curl -s -H "Authorization: Basic $AUTH" "${BASE}/wp/v2/plugins" | python3 -c "
import json, sys
plugins = json.load(sys.stdin)
for p in plugins:
    status = p.get('status', 'unknown')
    name = p.get('name', p.get('plugin', ''))
    print(f\"{status:10} | {name}\")
"
    ;;
  get-themes)
    curl -s -H "Authorization: Basic $AUTH" "${BASE}/wp/v2/themes" | python3 -c "
import json, sys
themes = json.load(sys.stdin)
for t in themes:
    status = t.get('status', '')
    name = t.get('name', {})
    name = name.get('rendered', '') if isinstance(name, dict) else name
    print(f\"{status:10} | {name}\")
"
    ;;
  *)
    echo "Unknown command: $CMD"
    exit 1
    ;;
esac
