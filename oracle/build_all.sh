#!/bin/sh
# Rebuild every case file from scratch.  Needs network once (spec download).
# usage: oracle/build_all.sh            (run from anywhere)
set -eu
ROOT=$(cd "$(dirname "$0")/.." && pwd)
PY="$ROOT/.venv/bin/python"
[ -x "$PY" ] || { python3 -m venv "$ROOT/.venv" && "$ROOT/.venv/bin/pip" install -q -r "$ROOT/oracle/requirements.txt"; }
SPEC="$ROOT/.specdl"          # untracked download area (the spec text is never committed)
mkdir -p "$SPEC"
if [ ! -f "$SPEC/x40310/content.xml" ]; then
  curl -sSL -o "$SPEC/d40310.odt" "https://www.oasis-open.org/committees/download.php/40310/document/public?id=40310"
  mkdir -p "$SPEC/x40310" && (cd "$SPEC/x40310" && unzip -o -q ../d40310.odt content.xml)
fi
[ -f "$SPEC/odf12-part2.html" ] || curl -sSL -o "$SPEC/odf12-part2.html" http://docs.oasis-open.org/office/v1.2/os/OpenDocument-v1.2-os-part2.html
nice -n 19 "$PY" -I "$ROOT/oracle/gen_openformula.py" "$SPEC/x40310/content.xml" "$SPEC/odf12-part2.html"
nice -n 19 "$PY" -I "$ROOT/oracle/gen_exact.py"
nice -n 19 "$PY" -I "$ROOT/oracle/crosscheck.py" --annotate
nice -n 19 "$PY" -I "$ROOT/oracle/index.py"
