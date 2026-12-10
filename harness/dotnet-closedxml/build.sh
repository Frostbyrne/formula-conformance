#!/usr/bin/env bash
# Restore ClosedXML (exact version pinned in harness.csproj; transitive pins in packages.lock.json)
# and build the harness.  Everything produced here is regenerable:
#   rm -rf .nuget obj bin .dotnet-home
set -euo pipefail
cd "$(dirname "$0")"
command -v dotnet >/dev/null || { echo ".NET SDK 10 required" >&2; exit 1; }
export NUGET_PACKAGES="$PWD/.nuget/packages"
export DOTNET_CLI_HOME="$PWD/.dotnet-home"
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1
export DOTNET_PROCESSOR_COUNT=1
LOCKED=""
[ -f packages.lock.json ] && LOCKED="--locked-mode"
nice -n 19 dotnet restore -m:1 $LOCKED
nice -n 19 dotnet build -c Release -m:1 --no-restore -nologo -v q
# smoke: info request
echo '{"op":"info"}' | ./run.sh
