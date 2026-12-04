#!/usr/bin/env bash
# Start one DogFoodAndFun chief cycle headless. launchd calls this every 48 hours.
# Logs go to logs/chief-<date>.log (gitignored). Notion holds the real record.
set -euo pipefail
BRAND_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$BRAND_DIR"
mkdir -p logs
exec claude -p "Use the dff-chief agent to run the DogFoodAndFun cycle now." \
  >> "logs/chief-$(date +%Y-%m-%d).log" 2>&1
