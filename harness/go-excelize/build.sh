#!/usr/bin/env bash
# Build the excelize harness (all outputs regenerable).
#   excelize v2.11.1 (latest release tag on 2026-12-10), pinned with go.sum; Go toolchain /usr/bin/go (1.26).
#   Module/build caches live inside this directory (.gopath/, .gocache/, both gitignored).
# Clean: chmod -R u+w .gopath && rm -rf .gopath .gocache harness-excelize   (~100 MB)
set -euo pipefail
cd "$(dirname "$0")"
df -h /home | tail -1
export GOPATH="$PWD/.gopath" GOMODCACHE="$PWD/.gopath/pkg/mod" GOCACHE="$PWD/.gocache"
export GOFLAGS="-p=1" GOMAXPROCS=1 GOTOOLCHAIN=local GOTELEMETRY=off
CORE=${CORE:-0}
nice -n 19 taskset -c "$CORE" /usr/bin/go mod download
nice -n 19 taskset -c "$CORE" /usr/bin/go build -trimpath -o harness-excelize .
echo '{"op":"info"}' | ./harness-excelize
