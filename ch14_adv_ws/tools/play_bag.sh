#!/usr/bin/env bash
# LAB-A6: /clock을 함께 발행하며 재생한다. 조회 노드는
# --ros-args -p use_sim_time:=true 로 실행해야 한다.
# 사용법: bash tools/play_bag.sh [bag폴더]
set -e
cd "$(dirname "$0")/.."
source tools/env.sh
IN="${1:-adv_bag}"
ros2 bag play "$IN" --clock
