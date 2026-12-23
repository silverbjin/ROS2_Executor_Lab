#!/usr/bin/env bash
# LAB 06. 정상/오류 주입/복구를 분리 실행. 전용 테스트 도메인에서만 사용.
set -eo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
mode="${1:-normal}"
case "$mode" in normal|fault|build) ;; *) echo "사용법: $0 [normal|fault|build]"; exit 2;; esac
[[ -f /opt/ros/jazzy/setup.bash ]] || { echo "NOT_RUN: ROS 2 Jazzy 미설치"; exit 2; }
source /opt/ros/jazzy/setup.bash
command -v colcon >/dev/null || { echo "NOT_RUN: colcon 미설치"; exit 2; }
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-76}"
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
unset ROS_LOCALHOST_ONLY
bash "$ROOT/scripts/sync_ros_logic.sh"
cd "$ROOT/ros_ws"
colcon build --packages-select ch16_safety --symlink-install
source install/setup.bash
[[ "$mode" == build ]] && exit 0
OUT="$(mktemp -d "$ROOT/runs/ros_${mode}_XXXXXX" 2>/dev/null)" || {
  mkdir -p "$ROOT/runs"; OUT="$(mktemp -d "$ROOT/runs/ros_${mode}_XXXXXX")"; }
export CH16_BAD_TOPIC=0
[[ "$mode" == fault ]] && export CH16_BAD_TOPIC=1
set +e
colcon test --packages-select ch16_safety --return-code-on-test-failure \
  --event-handlers console_direct+ --test-result-base "$OUT/results" 2>&1 | tee "$OUT/colcon.log"
rc=${PIPESTATUS[0]}
colcon test-result --test-result-base "$OUT/results" --verbose 2>&1 | tee "$OUT/test-result.log"
result_rc=${PIPESTATUS[0]}
set -e
python3 "$ROOT/scripts/check_ros_result.py" "$mode" "$OUT/results" "$rc" "$result_rc"
echo "Evidence: $OUT"
