#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
echo "빌드 완료. 새 터미널마다: source install/local_setup.bash"
