#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
for pkg in ch14_adv_robot ch14_adv_calib ch14_adv_fleet ch14_adv_ops; do
  PYTHONPATH="$PWD/src/$pkg" python3 -B -m unittest discover -v -s "src/$pkg/test"
done
