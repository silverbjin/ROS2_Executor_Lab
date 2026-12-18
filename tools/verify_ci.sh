#!/usr/bin/env bash
# CH15 검수 브랜치 전용 진입점: 기존 Executor CI 워크플로를 재사용한다.
# CI는 Public Lab 저장소에서만 돌린다. Instructor 저장소는 Actions 비활성화 유지.
set -e -o pipefail
cd "$(dirname "$0")/.."
need=()
command -v colcon >/dev/null 2>&1 || need+=(python3-colcon-common-extensions)
for pkg in rclpy launch_ros rclcpp_components rosidl_default_generators std_msgs; do
  [ -d "/opt/ros/jazzy/share/$pkg" ] || need+=("ros-jazzy-${pkg//_/-}")
done
if [ "${#need[@]}" -gt 0 ]; then
  apt-get update -qq
  apt-get install -y --no-install-recommends "${need[@]}"
fi
exec bash tools/verify_ch15_ci.sh
