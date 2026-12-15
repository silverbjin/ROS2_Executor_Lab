#!/usr/bin/env bash
set -eo pipefail
: "${ROS_DISTRO:?source /opt/ros/jazzy/setup.bash first}"
[[ "$ROS_DISTRO" == jazzy ]] || { echo 'Jazzy required'; exit 1; }
out="${1:-$HOME/ch09-r02-results}"
seconds="${CH09_SECONDS:-5}"
mkdir -p "$out"
bin="$(ros2 pkg prefix ch09_executor_lab)/lib/ch09_executor_lab"
pub=''
cleanup() {
  if [[ -n "$pub" ]]; then
    kill -TERM "$pub" 2>/dev/null || true
    for _ in {1..20}; do
      kill -0 "$pub" 2>/dev/null || break
      sleep .1
    done
    kill -KILL "$pub" 2>/dev/null || true
    wait "$pub" || true
    pub=''
  fi
}
trap cleanup EXIT
for mode in timer single short worker default split reentrant; do
  "$bin/talker" --period 0.05 >"$out/$mode.pub.log" 2>&1 &
  pub=$!
  sleep 1
  timeout 35 "$bin/observer" --mode "$mode" --seconds "$seconds" --out "$out/$mode.jsonl" | tee "$out/$mode.log"
  cleanup
done
