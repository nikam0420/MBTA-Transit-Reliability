#!/usr/bin/env bash
set -euo pipefail

python_bin="${MBTA_PYTHON:-python3}"

snapshot=$("$python_bin" ingest.py --route Red --limit 100 --path-only)
printf 'Saved snapshot to %s\n' "$snapshot"
"$python_bin" load.py "$snapshot"
