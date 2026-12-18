#!/usr/bin/env bash
# CH14 검수 브랜치 전용 진입점: 기존 Executor CI 워크플로를 재사용한다.
# CI는 Public Lab 저장소에서만 돌린다. Instructor 저장소는 Actions 비활성화 유지.
set -e -o pipefail
cd "$(dirname "$0")/.."
need=()
command -v colcon >/dev/null 2>&1 || need+=(python3-colcon-common-extensions)
python3 -c "import tf2_ros" >/dev/null 2>&1 || true
if [ ! -d /opt/ros/jazzy/share/tf2_ros ]; then
  need+=(ros-jazzy-tf2-ros ros-jazzy-tf2-tools ros-jazzy-geometry-msgs)
fi
if [ "${#need[@]}" -gt 0 ]; then
  apt-get update -qq
  apt-get install -y --no-install-recommends "${need[@]}"
fi
exec bash tools/verify_ch14_ci.sh
