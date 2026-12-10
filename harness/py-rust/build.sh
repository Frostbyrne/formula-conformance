#!/usr/bin/env bash
# Rebuild the Python engine environments for harness/py-rust (all outputs are regenerable).
#   .venv        system python3 (built with 3.14.6): formulas, xlcalculator, ironcalc  (requirements-main.txt)
#   .venv-pycel  CPython 3.12.12 (python-build-standalone via uv, in .pythons/): pycel (requirements-pycel.txt)
# pycel 1.0b30 needs Python < 3.14 (uses ast.Str) and openpyxl < 3.1 (DefinedNameDict API), hence its own venv.
# Clean: rm -rf .venv .venv-pycel .pythons .uvcache     (~550 MB)
set -euo pipefail
cd "$(dirname "$0")"
df -h /home | tail -1
nice -n 19 python3 -m venv .venv
nice -n 19 .venv/bin/pip install -q -r requirements-main.txt
UV_PYTHON_INSTALL_DIR="$PWD/.pythons" UV_CACHE_DIR="$PWD/.uvcache" nice -n 19 .venv/bin/uv python install 3.12.12
PY312=$(ls -d "$PWD"/.pythons/cpython-3.12.12-*/bin/python3.12 | head -1)
nice -n 19 "$PY312" -m venv .venv-pycel
nice -n 19 .venv-pycel/bin/pip install -q -r requirements-pycel.txt
rm -rf .uvcache
for e in formulas xlcalculator ironcalc; do echo '{"op":"info"}' | .venv/bin/python -I harness.py --engine $e; done
echo '{"op":"info"}' | .venv-pycel/bin/python -I harness.py --engine pycel
