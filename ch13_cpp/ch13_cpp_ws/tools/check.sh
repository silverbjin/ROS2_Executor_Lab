#!/usr/bin/env bash
# Python판 check.sh는 ROS 없이 unittest 12개를 돌렸지만, C++ gtest는
# colcon 빌드가 선행돼야 한다. 그래서 빌드+테스트를 한 번에 수행한다.
# 테스트 케이스는 Python판과 같은 12개(패키지당 4개)다.
set -e
cd "$(dirname "$0")/.."
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install \
  --packages-select ch13_basic ch13_state ch13_watchdog
colcon test --packages-select ch13_basic ch13_state ch13_watchdog \
  --event-handlers console_direct+
colcon test-result --verbose
echo "CHECK OK"
