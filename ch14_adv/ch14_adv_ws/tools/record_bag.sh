#!/usr/bin/env bash
# LAB-A6: 실행 중인 TF 방송을 bag으로 기록한다. Ctrl-C로 종료해야
# metadata.yaml이 확정된다. 사용법: bash tools/record_bag.sh [출력폴더]
set -e
cd "$(dirname "$0")/.."
source tools/env.sh
OUT="${1:-adv_bag}"
ros2 bag record -o "$OUT" /tf /tf_static
