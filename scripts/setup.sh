#!/usr/bin/env bash
# Creates the .venv virtual environment and installs the dependencies (Linux, WSL, Codespaces).
set -euo pipefail
cd "$(dirname "$0")/.."

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo "Environment ready. Activate it in every new terminal: source .venv/bin/activate"
