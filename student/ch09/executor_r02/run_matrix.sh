#!/usr/bin/env bash
set -eo pipefail
: "${ROS_DISTRO:?source /opt/ros/jazzy/setup.bash first}"
[[ "$ROS_DISTRO" == jazzy ]] || { echo 'Jazzy required'; exit 1; }
out="${1:-$HOME/ch09-r02-results}"
mkdir -p "$out"
for mode in timer single short worker default split reentrant; do
  "$(ros2 pkg prefix ch09_executor_lab)/lib/ch09_executor_lab/talker" --period 0.05 >"$out/$mode.pub.log" 2>&1 &
  pub=$!
  trap 'kill -INT "$pub" 2>/dev/null || true; wait "$pub" || true' EXIT
  sleep 1
  ros2 run ch09_executor_lab observer --mode "$mode" --seconds 5 --out "$out/$mode.jsonl" | tee "$out/$mode.log"
  kill -INT "$pub" 2>/dev/null || true
  wait "$pub" || true
  trap - EXIT
done
