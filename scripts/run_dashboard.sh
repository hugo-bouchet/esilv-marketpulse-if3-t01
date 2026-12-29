#!/usr/bin/env bash
# Starts the Dash dashboard. Examples:
#   ./scripts/run_dashboard.sh                   (Yahoo LIVE, falls back to the sample)
#   ./scripts/run_dashboard.sh --source sample   (offline)
set -euo pipefail
cd "$(dirname "$0")/.."

python src/main.py --dashboard "$@"
