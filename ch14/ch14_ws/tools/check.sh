#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
for pkg in ch14_basic ch14_time; do
  PYTHONPATH="$PWD/src/$pkg" python3 -B -m unittest discover -v -s "src/$pkg/test"
done
