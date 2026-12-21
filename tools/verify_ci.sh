#!/usr/bin/env bash
# CH16 심화 검수 브랜치 전용 진입점: 기존 Executor CI 워크플로를 재사용한다.
# CI는 Public Lab 저장소에서만 돌린다. Instructor 저장소는 Actions 비활성화 유지.
set -e -o pipefail
cd "$(dirname "$0")/.."
need=()
command -v colcon >/dev/null 2>&1 || need+=(python3-colcon-common-extensions)
[ -d /opt/ros/jazzy/share/launch_ros ] || need+=(ros-jazzy-launch-ros)
[ -d /opt/ros/jazzy/share/visualization_msgs ] || need+=(ros-jazzy-visualization-msgs)
[ -d /opt/ros/jazzy/share/diagnostic_msgs ] || need+=(ros-jazzy-diagnostic-msgs)
[ -d /opt/ros/jazzy/share/geometry_msgs ] || need+=(ros-jazzy-geometry-msgs)
[ -d /opt/ros/jazzy/share/rosbag2 ] || need+=(ros-jazzy-rosbag2 ros-jazzy-ros2bag ros-jazzy-rosbag2-storage-default-plugins)
[ -d /opt/ros/jazzy/share/ament_cmake_gtest ] || need+=(ros-jazzy-ament-cmake-gtest)
python3 -c 'import pytest' >/dev/null 2>&1 || need+=(python3-pytest)
if [ "${#need[@]}" -gt 0 ]; then
  apt-get update -qq
  apt-get install -y --no-install-recommends "${need[@]}"
fi
# launch_testing은 LAB-A7 원인 확정 대상: 설치 실패 시 HOLD로 축소한다(D-5).
if ! python3 -c 'import launch_testing' >/dev/null 2>&1; then
  apt-get update -qq || true
  apt-get install -y --no-install-recommends ros-jazzy-launch-testing \
    || echo "::warning::optional install failed: ros-jazzy-launch-testing (HOLD candidate)"
fi
exec bash tools/verify_ch16_adv_ci.sh
