#!/usr/bin/env bash
# CH14 C++판 검수 브랜치 전용 진입점: 기존 Executor CI 워크플로를 재사용한다.
# CI는 Public Lab 저장소에서만 돌린다. Instructor 저장소는 Actions 비활성화 유지.
set -e -o pipefail
cd "$(dirname "$0")/.."
need=()
command -v colcon >/dev/null 2>&1 || need+=(python3-colcon-common-extensions)
[ -d /opt/ros/jazzy/share/tf2_ros ] || need+=(ros-jazzy-tf2-ros ros-jazzy-tf2-tools ros-jazzy-tf2-msgs)
[ -d /opt/ros/jazzy/share/geometry_msgs ] || need+=(ros-jazzy-geometry-msgs)
[ -d /opt/ros/jazzy/share/sensor_msgs ] || need+=(ros-jazzy-sensor-msgs)
[ -d /opt/ros/jazzy/share/robot_state_publisher ] || need+=(ros-jazzy-robot-state-publisher)
[ -d /opt/ros/jazzy/share/rclcpp ] || need+=(ros-jazzy-rclcpp)
[ -d /opt/ros/jazzy/share/ament_cmake_gtest ] || need+=(ros-jazzy-ament-cmake-gtest)
[ -d /opt/ros/jazzy/share/ament_index_cpp ] || need+=(ros-jazzy-ament-index-cpp)
[ -d /opt/ros/jazzy/share/launch_ros ] || need+=(ros-jazzy-launch-ros)
[ -d /opt/ros/jazzy/share/rosbag2 ] || need+=(ros-jazzy-rosbag2 ros-jazzy-ros2bag ros-jazzy-rosbag2-storage-default-plugins)
if [ "${#need[@]}" -gt 0 ]; then
  apt-get update -qq
  apt-get install -y --no-install-recommends "${need[@]}"
fi
exec bash tools/verify_ch14_cpp_ci.sh
