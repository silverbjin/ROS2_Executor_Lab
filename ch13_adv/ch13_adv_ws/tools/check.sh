#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
for pkg in ch13_adv_profile ch13_adv_network ch13_adv_discovery ch13_adv_ops; do
  PYTHONPATH="$PWD/src/$pkg:$PWD/src/ch13_adv_profile" python3 -B -m unittest discover -v -s "src/$pkg/test"
done
