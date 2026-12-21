#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHONPATH="$PWD/src/ch16_basic" python3 -B -m unittest discover -v -s src/ch16_basic/test -p 'test_rules.py'
PYTHONPATH="$PWD/src/ch16_basic" python3 -B -m unittest discover -v -s src/ch16_basic/test -p 'test_exercise.py'
python3 -m py_compile src/ch16_basic/ch16_basic/*.py src/ch16_basic/launch/*.py
echo "CHECK OK"
