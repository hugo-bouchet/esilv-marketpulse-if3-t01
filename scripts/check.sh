#!/usr/bin/env bash
# Runs locally exactly the same checks as the CI (run it before every push).
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== 1/3 ruff check ==";          ruff check .
echo "== 2/3 ruff format --check =="; ruff format --check .
echo "== 3/3 pytest ==";              pytest -q
echo "All checks passed."
