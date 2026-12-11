#!/usr/bin/env bash
# Start the harness (JSON lines on stdin/stdout).  Pinned to one core; the driver adds nice -n 19.
set -euo pipefail
cd "$(dirname "$0")"
export DOTNET_CLI_HOME="$PWD/.dotnet-home" DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
export DOTNET_PROCESSOR_COUNT=1 DOTNET_gcServer=0 TZ=UTC LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8
CORE="${HARNESS_CORE:-$(( $(nproc) - 1 ))}"
exec taskset -c "$CORE" dotnet bin/Release/net10.0/linux-x64/harness.dll "$@"
