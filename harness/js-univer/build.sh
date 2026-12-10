#!/usr/bin/env bash
# Install the pinned Univer packages (exact versions in package.json, integrity hashes in package-lock.json).
# node_modules/ (~120 MB) is a regenerable build output: delete it freely, rerun this script.
# Needs ../js/common.js (shared JSON-lines protocol loop); ../js/node_modules is NOT needed.
set -euo pipefail
cd "$(dirname "$0")"
command -v node >/dev/null || { echo "node >= 22 required" >&2; exit 1; }
nice -n 19 npm ci --no-audit --no-fund
# smoke: info + one case
printf '%s\n' '{"op":"info"}' '{"op":"eval","cases":[{"formula":"=ROUND(A1,0)+LEN(A2)","cells":{"A1":2.5,"A2":"abc"}}]}' \
  | nice -n 19 taskset -c 0 node main.js
