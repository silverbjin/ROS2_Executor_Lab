#!/usr/bin/env bash
# C++판 check: 빌드 + gtest 실행 (Python판 check.sh의 unittest 대응).
set -euo pipefail
cd "$(dirname "$0")/.."
colcon build --symlink-install
colcon test --packages-select ch16_basic_cpp ch16_safety_cpp
colcon test-result --verbose
echo "CHECK OK"
