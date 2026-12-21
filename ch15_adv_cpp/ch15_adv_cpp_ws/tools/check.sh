#!/usr/bin/env bash
# C++판 check: rules gtest 3종만 빌드·실행한다(Python판 unittest에 대응).
set -euo pipefail
cd "$(dirname "$0")/.."
colcon build --packages-select ch15_adv_lifecycle_cpp ch15_adv_launch_cpp \
  ch15_adv_ops_cpp --cmake-args -DBUILD_TESTING=ON
./build/ch15_adv_lifecycle_cpp/test_rules
./build/ch15_adv_launch_cpp/test_rules
./build/ch15_adv_ops_cpp/test_rules
echo "CHECK OK"
