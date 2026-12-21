#!/usr/bin/env bash
# C++판 check: 빌드 + gtest (Python판 check.sh의 unittest 대응).
set -euo pipefail
cd "$(dirname "$0")/.."
set +u; source /opt/ros/jazzy/setup.bash; set -u
colcon build --symlink-install
colcon test --packages-select ch16_adv_observe_cpp ch16_adv_test_cpp
colcon test-result --verbose
echo "CHECK OK"
