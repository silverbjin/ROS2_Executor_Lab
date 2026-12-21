#!/usr/bin/env bash
# CH15 C++판 검수 브랜치 전용 진입점: 기존 Executor CI 워크플로를 재사용한다.
# CI는 Public Lab 저장소에서만 돌린다. Instructor 저장소는 Actions 비활성화 유지.
set -e -o pipefail
cd "$(dirname "$0")/.."
need=()
command -v colcon >/dev/null 2>&1 || need+=(python3-colcon-common-extensions)
[ -d /opt/ros/jazzy/share/launch_ros ] || need+=(ros-jazzy-launch-ros)
[ -d /opt/ros/jazzy/share/lifecycle_msgs ] || need+=(ros-jazzy-lifecycle-msgs)
[ -d /opt/ros/jazzy/share/rclcpp_components ] || need+=(ros-jazzy-rclcpp-components)
[ -d /opt/ros/jazzy/share/composition ] || need+=(ros-jazzy-composition)
[ -d /opt/ros/jazzy/share/rclcpp ] || need+=(ros-jazzy-rclcpp)
[ -d /opt/ros/jazzy/share/rclcpp_lifecycle ] || need+=(ros-jazzy-rclcpp-lifecycle)
[ -d /opt/ros/jazzy/share/ament_cmake_gtest ] || need+=(ros-jazzy-ament-cmake-gtest)
if [ "${#need[@]}" -gt 0 ]; then
  apt-get update -qq
  apt-get install -y --no-install-recommends "${need[@]}"
fi
exec bash tools/verify_ch15_cpp_ci.sh
