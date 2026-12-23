#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
cp robot_utils/safety.py ros_ws/src/ch16_safety/ch16_safety/safety.py
cmp robot_utils/safety.py ros_ws/src/ch16_safety/ch16_safety/safety.py
echo "Synced canonical Python logic into ROS package."
