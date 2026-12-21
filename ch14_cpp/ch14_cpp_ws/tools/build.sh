#!/usr/bin/env bash
# Python판 tools/build.sh와 같은 역할. C++은 컴파일이 필요해 빌드가 더 오래 걸린다.
set -e
cd "$(dirname "$0")/.."
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
echo "빌드 완료. 새 터미널마다: source install/local_setup.bash"
