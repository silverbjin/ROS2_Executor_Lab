#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
source /opt/ros/jazzy/setup.bash
case "${1:-all}" in
  1) packages=(ch13_basic) ;;
  2) packages=(ch13_state) ;;
  3) packages=(ch13_watchdog) ;;
  all) packages=(ch13_basic ch13_state ch13_watchdog) ;;
  *) echo '사용법: bash tools/build.sh [1|2|3|all]'; exit 2 ;;
esac
colcon list
colcon build --symlink-install --packages-up-to "${packages[@]}"
source install/local_setup.bash
for pkg in "${packages[@]}"; do
    ros2 pkg prefix "$pkg"
    ros2 pkg executables "$pkg"
done
