#!/bin/sh
# Runs the suites [tool.charter] claims. Quiet on a pass: one line.
set -eu
cd "$(dirname "$0")/../.."

if out=$(uv run --locked python -m charter 2>&1); then
    echo "90-project-charter OK"
else
    status=$?
    printf '%s\n' "$out"
    exit "$status"
fi
