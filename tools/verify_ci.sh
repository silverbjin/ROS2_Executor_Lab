#!/usr/bin/env bash
# CH13 심화 검수 브랜치 전용 진입점: 기존 Executor CI 워크플로를 재사용한다.
# CI는 Public Lab 저장소에서만 돌린다. Instructor 저장소는 Actions 비활성화 유지.
set -e -o pipefail
cd "$(dirname "$0")/.."
need=()
command -v colcon >/dev/null 2>&1 || need+=(python3-colcon-common-extensions)
[ -d /opt/ros/jazzy/share/launch_ros ] || need+=(ros-jazzy-launch-ros)
[ -d /opt/ros/jazzy/share/rosbag2 ] || need+=(ros-jazzy-rosbag2 ros-jazzy-ros2bag ros-jazzy-rosbag2-storage-default-plugins)
if [ "${#need[@]}" -gt 0 ]; then
  apt-get update -qq
  apt-get install -y --no-install-recommends "${need[@]}"
fi
# RMW 벤더·Discovery Server 도구는 가용성 실측 대상: 설치 실패 시 HOLD로
# 축소하고 검수를 계속한다(설계 §6.1).
optional=()
ls /opt/ros/jazzy/lib/librmw_cyclonedds_cpp.so >/dev/null 2>&1 || optional+=(ros-jazzy-rmw-cyclonedds-cpp)
[ -x /opt/ros/jazzy/bin/fastdds ] || optional+=(ros-jazzy-fastdds)
if [ "${#optional[@]}" -gt 0 ]; then
  apt-get update -qq || true
  for pkg in "${optional[@]}"; do
    apt-get install -y --no-install-recommends "$pkg" \
      || echo "::warning::optional install failed: $pkg (HOLD candidate)"
  done
fi
exec bash tools/verify_ch13_adv_ci.sh
