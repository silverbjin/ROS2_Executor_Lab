#!/usr/bin/env bash
# CH16 C++판 CI 검수: 본편 ch16_cpp_ws + 심화 ch16_adv_cpp_ws 빌드·gtest·
# 노드 실행 판정(Python판과 동일 거동). Solution은 포함하지 않는다.
# GUI 화면 확인은 NOT_RUN 분리.
set -u
cd "$(dirname "$0")/.."
RUN="results/ci_ch16_cpp_$(date -u +%Y%m%dT%H%M%SZ)_$$"
mkdir -p "$RUN"
failed=0
note() { printf '%s\n' "$*" | tee -a "$RUN/summary.txt"; }
check() { if grep -q "$3" "$2" 2>/dev/null; then note "PASS $1"; else note "FAIL $1 (pattern: $3)"; failed=1; fi; }
count_in() { grep -c "$2" "$1" 2>/dev/null || true; }

note "start verify_ch16_cpp"
trap 'note "ERR line=$LINENO cmd=$BASH_COMMAND"' ERR
command -v ros2 colcon launch_test || true
set +u; source /opt/ros/jazzy/setup.bash; set -u
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-46}"

(cd ch16_cpp_ws && colcon build --symlink-install) > "$RUN/build_main.log" 2>&1 \
  && note "PASS main colcon build" || { note "FAIL main colcon build"; failed=1; }
(cd ch16_adv_cpp_ws && colcon build --symlink-install) > "$RUN/build_adv.log" 2>&1 \
  && note "PASS adv colcon build" || { note "FAIL adv colcon build"; failed=1; }
(cd ch16_cpp_ws && colcon test --packages-select ch16_basic_cpp ch16_safety_cpp \
  && colcon test-result --verbose) > "$RUN/gtest_main.log" 2>&1 \
  && note "PASS main gtest" || { note "FAIL main gtest"; failed=1; }
(cd ch16_adv_cpp_ws && colcon test --packages-select ch16_adv_observe_cpp ch16_adv_test_cpp \
  && colcon test-result --verbose) > "$RUN/gtest_adv.log" 2>&1 \
  && note "PASS adv gtest" || { note "FAIL adv gtest"; failed=1; }
grep -h "tests, 0 errors" "$RUN/gtest_main.log" "$RUN/gtest_adv.log" >> "$RUN/summary.txt" 2>/dev/null || true

set +u; source ch16_cpp_ws/install/local_setup.bash; source ch16_adv_cpp_ws/install/local_setup.bash; set -u
ros2 pkg executables ch16_basic_cpp > "$RUN/executables.txt" 2>&1 || true
ros2 pkg executables ch16_adv_observe_cpp >> "$RUN/executables.txt" 2>&1 || true
cat "$RUN/executables.txt"
check "executables registered" "$RUN/executables.txt" "ch16_basic_cpp fault_node"

run_bg() { local log="$1"; shift; setsid "$@" > "$log" 2>&1 & echo $!; }
stop_bg() { kill -INT -- "-$1" 2>/dev/null; sleep 1; kill -TERM -- "-$1" 2>/dev/null; sleep 1; kill -KILL -- "-$1" 2>/dev/null; wait "$1" 2>/dev/null; true; }
NS=(--ros-args -r __ns:=/ch16)
NSA=(--ros-args -r __ns:=/ch16_adv)

# D-01 신호 흐름: publisher + listener
pid_l=$(run_bg "$RUN/listener.log" ros2 run ch16_basic_cpp listener "${NS[@]}")
sleep 1
pid_p=$(run_bg "$RUN/signal.log" ros2 run ch16_basic_cpp signal_publisher "${NS[@]}")
sleep 3
stop_bg "$pid_p"; stop_bg "$pid_l"
check "D-01 listener receives" "$RUN/listener.log" "RECEIVED data=signal="
note "D-01 received=$(count_in "$RUN/listener.log" 'RECEIVED')"

# D-02 Marker: 기본 scale 0(TODO-1) 발행 확인 + scale 0.5 조건
timeout -k 2 -s INT 4 ros2 run ch16_basic_cpp marker_publisher "${NS[@]}" \
  > "$RUN/marker_default.log" 2>&1 || true
check "D-02 marker default scale0" "$RUN/marker_default.log" "MARKER_PUBLISHED frame=map scale=0"
pid_m=$(run_bg "$RUN/marker.log" ros2 run ch16_basic_cpp marker_publisher "${NS[@]}" \
  -p scale:=0.5)
sleep 2
timeout 5 ros2 topic echo --once /ch16/obstacle_marker visualization_msgs/msg/Marker \
  > "$RUN/marker_echo.log" 2>&1 || true
stop_bg "$pid_m"
check "D-02 marker topic scale" "$RUN/marker_echo.log" "x: 0.5"

# D-04 예외 처리: handled 생존+정지, unhandled 종료 코드
timeout -k 2 -s INT 5 ros2 run ch16_basic_cpp fault_node "${NS[@]}" \
  > "$RUN/fault_handled.log" 2>&1 || true
check "D-04 fault handled" "$RUN/fault_handled.log" "FAULT_HANDLED stop=0.0"
code=0
timeout -k 2 -s INT 5 ros2 run ch16_basic_cpp fault_node "${NS[@]}" \
  -p handle_exception:=false > "$RUN/fault_unhandled.log" 2>&1 || code=$?
check "D-04 fault unhandled" "$RUN/fault_unhandled.log" "FAULT_UNHANDLED"
note "D-04 unhandled exit=$code"

# D-03 bag 기록·재생: C++ signal 기록 후 bag_listener 재생 수신
pid_src=$(run_bg "$RUN/bag_src.log" ros2 run ch16_adv_observe_cpp signal_source "${NSA[@]}")
sleep 1
(cd "$RUN" && timeout -k 2 -s INT 4 ros2 bag record -o bag1 /ch16_adv/signal) \
  > "$RUN/bag_record.log" 2>&1 || true
stop_bg "$pid_src"
pid_bl=$(run_bg "$RUN/bag_listener.log" ros2 run ch16_adv_record_cpp bag_listener "${NSA[@]}")
sleep 3
timeout -k 2 -s INT 15 ros2 bag play "$RUN/bag1" > "$RUN/bag_play.log" 2>&1 || true
sleep 2
if ! grep -q "RECEIVED count=" "$RUN/bag_listener.log" 2>/dev/null; then
  timeout -k 2 -s INT 15 ros2 bag play "$RUN/bag1" >> "$RUN/bag_play.log" 2>&1 || true
  sleep 2
fi
stop_bg "$pid_bl"
check "D-03 bag replay received" "$RUN/bag_listener.log" "RECEIVED count="
note "D-03 bag received=$(count_in "$RUN/bag_listener.log" 'RECEIVED count=')"

# LAB-A2 regression_judge 판정
ros2 run ch16_adv_record_cpp regression_judge --received 24 --min-count 10 \
  > "$RUN/judge_pass.log" 2>&1 && note "PASS A2 judge pass" || { note "FAIL A2 judge pass"; failed=1; }
if ros2 run ch16_adv_record_cpp regression_judge --received 0 --min-count 10 \
  > "$RUN/judge_fail.log" 2>&1; then
  note "FAIL A2 judge detects low count"; failed=1
else
  note "PASS A2 judge detects low count"
fi

# LAB-A3 MarkerArray + 진단 토픽
pid_ma=$(run_bg "$RUN/marker_array.log" ros2 run ch16_adv_observe_cpp marker_array_pub "${NSA[@]}")
sleep 2
timeout 5 ros2 topic echo --once /ch16_adv/diagnostics diagnostic_msgs/msg/DiagnosticArray \
  > "$RUN/diag_echo.log" 2>&1 || true
timeout 5 ros2 topic echo --once /ch16_adv/obstacle_markers visualization_msgs/msg/MarkerArray \
  > "$RUN/markers_echo.log" 2>&1 || true
stop_bg "$pid_ma"
check "A3 diagnostics" "$RUN/diag_echo.log" "markers=3"
check "A3 marker array" "$RUN/markers_echo.log" "obstacles"

# LAB-A4 로그 throttle: 무제한 vs throttle 1초 정보 로그 수 비교
timeout -k 2 -s INT 3 ros2 run ch16_adv_observe_cpp noisy_node "${NSA[@]}" \
  > "$RUN/noisy_raw.log" 2>&1 || true
timeout -k 2 -s INT 3 ros2 run ch16_adv_observe_cpp noisy_node "${NSA[@]}" \
  -p throttle_sec:=1.0 > "$RUN/noisy_throttle.log" 2>&1 || true
raw=$(count_in "$RUN/noisy_raw.log" 'tick '); thr=$(count_in "$RUN/noisy_throttle.log" 'tick ')
note "A4 info lines raw=$raw throttle=$thr"
if [ "$thr" -lt "$raw" ] && grep -q "injected error event" "$RUN/noisy_throttle.log"; then
  note "PASS A4 throttle reduces info, error kept"
else
  note "FAIL A4 throttle"; failed=1
fi

# LAB-A5 fault injection: exception 처리 생존, exit 시 watchdog SAFE_STOP
timeout -k 2 -s INT 5 ros2 run ch16_adv_fault_cpp fault_injector "${NSA[@]}" \
  -p mode:=exception > "$RUN/inject_exc.log" 2>&1 || true
check "A5 exception handled" "$RUN/inject_exc.log" "FAULT exception handled stop_cmd=0.0"
pid_wd=$(run_bg "$RUN/watchdog.log" ros2 run ch16_adv_fault_cpp watchdog "${NSA[@]}")
sleep 1
pid_fi=$(run_bg "$RUN/inject_exit.log" ros2 run ch16_adv_fault_cpp fault_injector "${NSA[@]}" \
  -p mode:=exit)
sleep 5
stop_bg "$pid_fi"; stop_bg "$pid_wd"
check "A5 watchdog safe stop" "$RUN/watchdog.log" "SAFE_STOP"

# LAB-A7 launch_testing (C++ 실행 파일 대상)
if python3 -c 'import launch_testing' >/dev/null 2>&1; then
  timeout -k 5 60 launch_test ch16_adv_cpp_ws/src/ch16_adv_test_cpp/test/test_integration.py \
    > "$RUN/launch_testing.log" 2>&1 \
    && note "PASS A7 launch_testing" || { note "FAIL A7 launch_testing"; failed=1; }
else
  note "HOLD A7 launch_testing not installed"
fi

note "summary failed=$failed"
echo "::notice::CH16 CPP CI $(grep -c '^PASS' "$RUN/summary.txt") PASS, $(grep -c '^FAIL' "$RUN/summary.txt") FAIL, $(grep -c '^HOLD' "$RUN/summary.txt") HOLD | $(grep '^FAIL' "$RUN/summary.txt" | tr '\n' ';')"
cat "$RUN/summary.txt"
exit $failed

# R2 reverify rerun 2026-12-28 (timing flake check)
