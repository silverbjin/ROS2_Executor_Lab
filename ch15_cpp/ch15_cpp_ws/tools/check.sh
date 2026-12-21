#!/usr/bin/env bash
# C++판 check: rules gtest만 빌드·실행한다(Python판 unittest에 대응).
set -euo pipefail
cd "$(dirname "$0")/.."
colcon build --packages-select ch15_basic_cpp --cmake-args -DBUILD_TESTING=ON
./build/ch15_basic_cpp/test_rules
echo "CHECK OK"
