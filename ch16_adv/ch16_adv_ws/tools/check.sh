#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHONPATH="$PWD/src/ch16_adv_observe" python3 -B -m unittest discover -v -s src/ch16_adv_observe/test -p 'test_rules.py'
PYTHONPATH="$PWD/src/ch16_adv_observe" python3 -B -m unittest discover -v -s src/ch16_adv_observe/test -p 'test_exercise.py'
python3 -m py_compile src/ch16_adv_observe/ch16_adv_observe/*.py src/ch16_adv_record/ch16_adv_record/*.py src/ch16_adv_fault/ch16_adv_fault/*.py src/ch16_adv_test/test/test_integration.py
echo "CHECK OK"
