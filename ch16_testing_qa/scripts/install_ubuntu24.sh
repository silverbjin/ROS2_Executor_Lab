#!/usr/bin/env bash
# Ubuntu 24.04 전용. 기본: 단위 테스트 도구, --ros: Jazzy 의존성 추가.
set -euo pipefail
case "${1:-}" in ""|--ros) ;; *) echo "사용법: bash scripts/install_ubuntu24.sh [--ros]"; exit 2;; esac
source /etc/os-release
[[ "$ID" == ubuntu && "$VERSION_ID" == 24.04 ]] || {
  echo "Ubuntu 24.04에서 실행하세요. 현재: $PRETTY_NAME"; exit 2; }
SUDO=()
if (( EUID != 0 )); then SUDO=(sudo); fi
"${SUDO[@]}" apt-get update
"${SUDO[@]}" apt-get install -y python3 python3-pytest build-essential cmake libgtest-dev git unzip
if [[ "${1:-}" == --ros ]]; then
  if ! apt-cache show ros-jazzy-ros-base >/dev/null 2>&1; then
    echo "ROS 2 apt 저장소가 없습니다. 공식 Jazzy Ubuntu 설치 안내의 저장소 설정을 먼저 완료하세요:"
    echo "https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html"
    exit 2
  fi
  "${SUDO[@]}" apt-get install -y ros-jazzy-ros-base ros-jazzy-rclpy ros-jazzy-std-msgs \
    ros-jazzy-ament-cmake ros-jazzy-ament-cmake-python ros-jazzy-launch-ros \
    ros-jazzy-launch-testing ros-jazzy-launch-testing-ament-cmake \
    ros-jazzy-rosbag2 ros-jazzy-rosbag2-storage-mcap python3-colcon-common-extensions
fi
python3 --version
python3 -m pytest --version
g++ --version | head -n 1
cmake --version
