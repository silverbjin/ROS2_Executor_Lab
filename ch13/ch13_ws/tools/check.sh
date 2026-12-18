#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
for pkg in ch13_basic ch13_state ch13_watchdog; do
  PYTHONPATH="$PWD/src/$pkg" python3 -B -m unittest discover -v -s "src/$pkg/test"
done
