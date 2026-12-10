#!/usr/bin/env bash
# Install the pinned JS engines (exact versions in package.json, integrity hashes in package-lock.json).
# node_modules/ (~45 MB) is a regenerable build output: delete it freely, rerun this script.
set -euo pipefail
cd "$(dirname "$0")"
command -v node >/dev/null || { echo "node >= 22 required" >&2; exit 1; }
nice -n 19 npm ci --no-audit --no-fund
nice -n 19 node selftest.js
