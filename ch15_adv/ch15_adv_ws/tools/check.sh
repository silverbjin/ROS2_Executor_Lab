#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
for pkg in ch15_adv_lifecycle ch15_adv_launch ch15_adv_ops; do
  PYTHONPATH="$PWD/src/$pkg" python3 -B -m unittest discover -v -s "src/$pkg/test"
done
python3 -m py_compile src/*/*/*.py src/*/launch/*.py
echo "CHECK OK"
