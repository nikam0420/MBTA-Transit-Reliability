#!/usr/bin/env bash
set -euo pipefail

output=$(python3 ingest.py --route Red --limit 100)
printf '%s\n' "$output"

snapshot=${output##* to }
python3 load.py "$snapshot"
