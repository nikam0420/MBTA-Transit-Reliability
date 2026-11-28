#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
mkdir -p data

{
    printf '\nRun started: %s\n' "$(date)"
    if bash pipeline.sh; then
        printf 'Run succeeded: %s\n' "$(date)"
    else
        status=$?
        printf 'Run failed: %s (exit code %s)\n' "$(date)" "$status"
        exit "$status"
    fi
} >> data/pipeline.log 2>&1
