#!/usr/bin/env bash
set -euo pipefail

snapshot=$(python3 ingest.py --route Red --limit 100 --path-only)
printf 'Saved snapshot to %s\n' "$snapshot"
python3 load.py "$snapshot"
