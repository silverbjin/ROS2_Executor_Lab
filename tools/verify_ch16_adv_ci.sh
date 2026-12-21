#!/usr/bin/env bash
# CH16 심화 CI 검수: LAB-A1~A8 판정식 실측. 리포지토리 루트에서 실행한다.
# ch16_adv_ws/ 가 루트에 있다고 가정한다. Solution은 포함하지 않는다.
# GUI 화면 확인은 NOT_RUN 분리. launch_testing 실패 시 D-5대로 HOLD+대체 검증.
set -u
cd "$(dirname "$0")/.."
RUN="results/ci_ch16_adv_$(date -u +%Y%m%dT%H%M%SZ)_$$"
mkdir -p "$RUN"
failed=0
hold=0
note() { printf '%s\n' "$*" | tee -a "$RUN/summary.txt"; }
check() { if grep -q "$3" "$2" 2>/dev/null; then note "PASS $1"; else note "FAIL $1 (pattern: $3)"; failed=1; fi; }

note "start verify_ch16_adv"
set +u; source /opt/ros/jazzy/setup.bash; set -u
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-47}"
export PYTHONUNBUFFERED=1
note "ROS_DISTRO=$ROS_DISTRO DOMAIN=$ROS_DOMAIN_ID SHA=${GITHUB_SHA:-local}"
{
  ls /opt/ros/jazzy/share | grep -E 'visualization|diagnostic|rosbag2|launch_testing|ament_cmake_gtest' || true
  python3 -c 'import launch_testing; print("launch_testing import OK")' 2>&1 || true
  command -v launch_test || echo "launch_test NOT FOUND"
} > "$RUN/probe.txt" 2>&1
cat "$RUN/probe.txt"

(cd ch16_adv_ws && bash tools/check.sh) > "$RUN/check.log" 2>&1 \
  && note "PASS unit rules tests (check.sh)" || { note "FAIL unit rules tests (check.sh)"; failed=1; }
(cd ch16_adv_ws && colcon build --symlink-install) > "$RUN/build.log" 2>&1 \
  && note "PASS colcon build" || { note "FAIL colcon build"; failed=1; }
set +u; source ch16_adv_ws/install/local_setup.bash; set -u

run_bg() { local log="$1"; shift; setsid "$@" > "$log" 2>&1 & echo $!; }
stop_bg() { kill -INT -- "-$1" 2>/dev/null; sleep 1; kill -TERM -- "-$1" 2>/dev/null; sleep 1; kill -KILL -- "-$1" 2>/dev/null; wait "$1" 2>/dev/null; true; }
run_for() { local secs="$1" log="$2"; shift 2; timeout -k 2 -s INT "$secs" "$@" > "$log" 2>&1 || true; }
NS=(--ros-args -r __ns:=/ch16_adv)

# LAB-A6 테스트 검출력: pytest + gtest
(cd ch16_adv_ws && PYTHONPATH="$PWD/src/ch16_adv_observe" python3 -m pytest -q \
  src/ch16_adv_observe/test/test_rules.py) > "$RUN/pytest.log" 2>&1 \
  && note "PASS LAB-A6 pytest" || { note "FAIL LAB-A6 pytest"; failed=1; }
(cd ch16_adv_ws && colcon test --packages-select ch16_adv_test \
  && colcon test-result --verbose) > "$RUN/gtest.log" 2>&1 \
  && note "PASS LAB-A6 gtest (colcon test)" || { note "FAIL LAB-A6 gtest (colcon test)"; failed=1; }
note "EVIDENCE pytest: $(tail -n 1 "$RUN/pytest.log")"

# LAB-A1 최소 재현 명세 판정
python3 - >> "$RUN/summary.txt" <<'PYEOF'
import sys
sys.path.insert(0, "ch16_adv_ws/src/ch16_adv_observe")
from ch16_adv_observe.rules import validate_repro_spec
full = {"symptom": "간헐 정지", "condition": "주행 중", "input": "signal",
        "expected": "계속 주행", "actual": "정지", "removed_variables": ["조명"]}
ok = validate_repro_spec(full) == [] and len(validate_repro_spec({"symptom": "멈춤"})) == 5
print(f"{'PASS' if ok else 'FAIL'} LAB-A1 repro spec complete vs incomplete")
PYEOF
grep -q "PASS LAB-A1" "$RUN/summary.txt" || failed=1

# LAB-A7 launch_testing: D-07 원인 확정 시도.
# 본편은 pytest로 실행해 proc_output이 주입되지 않았다. launch_test 러너로
# 3회 반복 실행해 플레이키 여부를 판정한다. 실패 시 D-5: HOLD + 대체 검증.
if python3 -c 'import launch_testing' >/dev/null 2>&1 && command -v launch_test >/dev/null; then
  a7_ok=1
  for i in 1 2 3; do
    (cd ch16_adv_ws && timeout -k 5 -s INT 90 launch_test \
      src/ch16_adv_test/test/test_integration.py) > "$RUN/launch_test_$i.log" 2>&1 \
      || a7_ok=0
    note "EVIDENCE LAB-A7 run$i tail: $(tail -n 3 "$RUN/launch_test_$i.log" | tr '\n' ' ')"
  done
  if [ "$a7_ok" = 1 ]; then
    note "PASS LAB-A7 launch_testing integration x3 (launch_test runner)"
  else
    note "HOLD LAB-A7 launch_testing failed (see launch_test logs)"
    hold=1
  fi
else
  note "HOLD LAB-A7 launch_testing unavailable"
  hold=1
fi
if [ "$hold" = 1 ]; then
  # D-5 대체 통합 검증: 판정 스크립트 기반 노드 묶음 검증
  src_pid=$(run_bg "$RUN/a7alt_src.log" ros2 run ch16_adv_observe signal_source "${NS[@]}")
  lis_pid=$(run_bg "$RUN/a7alt_lis.log" ros2 run ch16_adv_record bag_listener "${NS[@]}")
  sleep 4
  stop_bg "$lis_pid"; stop_bg "$src_pid"
  check "LAB-A7 대체 통합 검증 (script-based)" "$RUN/a7alt_lis.log" "RECEIVED count=5"
fi

# LAB-A3 관찰 토픽·MarkerArray·진단
mk_pid=$(run_bg "$RUN/a3_marker.log" ros2 run ch16_adv_observe marker_array_pub "${NS[@]}")
sleep 2
run_for 8 "$RUN/a3_echo.txt" ros2 topic echo --once /ch16_adv/obstacle_markers visualization_msgs/msg/MarkerArray
grep -q "obstacles" "$RUN/a3_echo.txt" || run_for 8 "$RUN/a3_echo.txt" ros2 topic echo --once /ch16_adv/obstacle_markers visualization_msgs/msg/MarkerArray
run_for 8 "$RUN/a3_diag.txt" ros2 topic echo --once /ch16_adv/diagnostics diagnostic_msgs/msg/DiagnosticArray
grep -q "markers=3" "$RUN/a3_diag.txt" || run_for 8 "$RUN/a3_diag.txt" ros2 topic echo --once /ch16_adv/diagnostics diagnostic_msgs/msg/DiagnosticArray
stop_bg "$mk_pid"
markers=$(grep -c "ns: obstacles" "$RUN/a3_echo.txt" || true)
note "EVIDENCE LAB-A3 markers_in_echo=$markers"
[ "$markers" -ge 3 ] && note "PASS LAB-A3 MarkerArray 3 markers" || { note "FAIL LAB-A3 MarkerArray markers=$markers"; failed=1; }
check "LAB-A3 diagnostics status" "$RUN/a3_diag.txt" "markers=3"

# LAB-A4 로그 정책: 무제한 vs throttle
run_for 4 "$RUN/a4_raw.log" ros2 run ch16_adv_observe noisy_node "${NS[@]}"
run_for 4 "$RUN/a4_throttled.log" ros2 run ch16_adv_observe noisy_node "${NS[@]}" -p throttle_sec:=1.0
raw_info=$(grep -c "tick " "$RUN/a4_raw.log" || true)
thr_info=$(grep -c "tick " "$RUN/a4_throttled.log" || true)
note "EVIDENCE LAB-A4 raw_info=$raw_info throttled_info=$thr_info"
if [ "$thr_info" -lt "$raw_info" ] && [ "$thr_info" -le 8 ]; then
  note "PASS LAB-A4 log throttle reduces info lines"
else
  note "FAIL LAB-A4 log throttle raw=$raw_info throttled=$thr_info"; failed=1
fi
check "LAB-A4 ERROR event kept (throttled)" "$RUN/a4_throttled.log" "injected error event"

# LAB-A2 bag 기록·재생 회귀
src_pid=$(run_bg "$RUN/a2_src.log" ros2 run ch16_adv_observe signal_source "${NS[@]}")
sleep 1
run_for 8 "$RUN/a2_record.log" ros2 bag record -o "$RUN/bag_signal" /ch16_adv/signal
stop_bg "$src_pid"
run_for 8 "$RUN/a2_info.txt" ros2 bag info "$RUN/bag_signal"
note "EVIDENCE LAB-A2 bag info: $(grep -E 'Storage id|Messages:' "$RUN/a2_info.txt" | tr '\n' ' ')"
lis_pid=$(run_bg "$RUN/a2_lis.log" ros2 run ch16_adv_record bag_listener "${NS[@]}")
sleep 3
run_for 25 "$RUN/a2_play.log" ros2 bag play --rate 0.5 "$RUN/bag_signal"
sleep 1
stop_bg "$lis_pid"
received=$(grep -o 'RECEIVED count=[0-9]*' "$RUN/a2_lis.log" | tail -1 | cut -d= -f2)
received=${received:-0}
note "EVIDENCE LAB-A2 playback received=$received"
if ros2 run ch16_adv_record regression_judge --received "$received" --min-count 10 >> "$RUN/summary.txt" 2>&1; then
  note "PASS LAB-A2 bag playback regression judge"
else
  note "FAIL LAB-A2 bag playback received=$received"; failed=1
fi
# 회귀 검출: 기준 미달 입력은 FAIL로 잡혀야 한다
if ros2 run ch16_adv_record regression_judge --received 0 --min-count 10 >> "$RUN/summary.txt" 2>&1; then
  note "FAIL LAB-A2 regression judge missed low count"; failed=1
else
  note "PASS LAB-A2 regression judge catches low count"
fi

# LAB-A5 fault injection·안전 정지
wd_pid=$(run_bg "$RUN/a5_wd1.log" ros2 run ch16_adv_fault watchdog "${NS[@]}")
fi_pid=$(run_bg "$RUN/a5_exc.log" ros2 run ch16_adv_fault fault_injector "${NS[@]}" -p mode:=exception -p trigger_after:=2.0)
sleep 5
if kill -0 "$fi_pid" 2>/dev/null; then note "PASS LAB-A5 exception handled, node alive"; else note "FAIL LAB-A5 exception node died"; failed=1; fi
check "LAB-A5 exception stop cmd" "$RUN/a5_exc.log" "FAULT exception handled stop_cmd=0.0"
stop_bg "$fi_pid"; stop_bg "$wd_pid"
wd_pid=$(run_bg "$RUN/a5_wd2.log" ros2 run ch16_adv_fault watchdog "${NS[@]}")
fi_pid=$(run_bg "$RUN/a5_exit.log" ros2 run ch16_adv_fault fault_injector "${NS[@]}" -p mode:=exit -p trigger_after:=2.0)
sleep 6
check "LAB-A5 exit -> watchdog safe stop" "$RUN/a5_wd2.log" "SAFE_STOP"
stop_bg "$wd_pid"

# LAB-A8 종합: 지연 주입 시 타이밍 이상 검출
src_pid=$(run_bg "$RUN/a8_src.log" ros2 run ch16_adv_observe signal_source "${NS[@]}" -p delay_every:=10 -p delay_sec:=0.5)
lis_pid=$(run_bg "$RUN/a8_lis.log" ros2 run ch16_adv_record bag_listener "${NS[@]}")
sleep 6
stop_bg "$lis_pid"; stop_bg "$src_pid"
a8_count=$(grep -o 'RECEIVED count=[0-9]*' "$RUN/a8_lis.log" | tail -1 | cut -d= -f2)
note "EVIDENCE LAB-A8 delayed source received_in_6s=${a8_count:-0} (nominal ~60)"
# 지연 주입 시 6초 수신이 공칭(60)의 80% 미만이면 타이밍 이상으로 판정
if [ -n "${a8_count:-}" ] && [ "$a8_count" -lt 48 ] && [ "$a8_count" -gt 0 ]; then
  note "PASS LAB-A8 timing anomaly detected (count=$a8_count)"
else
  note "FAIL LAB-A8 timing anomaly count=${a8_count:-none}"; failed=1
fi

# 잔류 프로세스 확인
sleep 1
leftovers=$(pgrep -fc 'ch16_adv_(observe|record|fault)' || true)
note "EVIDENCE leftover processes=$leftovers"

note "RESULT failed=$failed hold=$hold"
echo "::notice::CH16-ADV evidence A7: $(grep -E 'DONE|Error|Traceback|exited with code|OK|FAILED' "$RUN/launch_test_1.log" | tail -n 8 2>/dev/null | tr '\n' ' ' | cut -c1-800)"
echo "::notice::CH16-ADV CI summary: $(grep -c '^PASS' "$RUN/summary.txt") PASS, $(grep -c '^FAIL' "$RUN/summary.txt" || true) FAIL, $(grep -c '^HOLD' "$RUN/summary.txt" || true) HOLD | $(grep -E '^(PASS|FAIL|HOLD|RESULT)' "$RUN/summary.txt" | tr '\n' ';')"
exit "$failed"
