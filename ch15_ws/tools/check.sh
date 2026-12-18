#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHONPATH="$PWD/src/ch15_basic" python3 -B -m unittest discover -v -s src/ch15_basic/test
python3 -m py_compile src/ch15_basic/ch15_basic/*.py src/ch15_basic/launch/*.py
echo "CHECK OK"
