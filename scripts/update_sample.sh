#!/usr/bin/env bash
# Regenerates the offline sample in data/sample/ from Yahoo Finance (network required).
set -euo pipefail
cd "$(dirname "$0")/.."

PYTHONPATH=src python -m data.sample_provider
