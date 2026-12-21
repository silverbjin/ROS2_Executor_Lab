#!/usr/bin/env bash
# CH16 P04 CI 검수: P03 계약 D-01~D-07, E-01~E-05, F-01~F-06 판정식 실측.
# 리포지토리 루트에서 실행한다. ch16_ws/ 가 루트에 있다고 가정한다.
# Solution은 이 브랜치에 포함하지 않는다. GUI 화면 확인은 NOT_RUN 분리.
set -u
cd "$(dirname "$0")/.."
RUN="results/ci_ch16_$(date -u +%Y%m%dT%H%M%SZ)_$$"
mkdir -p "$RUN"
failed=0
note() { printf '%s\n' "$*" | tee -a "$RUN/summary.txt"; }
check() { if grep -q "$3" "$2" 2>/dev/null; then note "PASS $1"; else note "FAIL $1 (pattern: $3)"; failed=1; fi; }
count_in() { grep -c "$2" "$1" 2>/dev/null || true; }

note "start verify_ch16"
set +u; source /opt/ros/jazzy/setup.bash; set -u
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-46}"
export PYTHONUNBUFFERED=1
note "ROS_DISTRO=$ROS_DISTRO DOMAIN=$ROS_DOMAIN_ID SHA=${GITHUB_SHA:-local}"
{
  ls /opt/ros/jazzy/share | grep -E 'visualization|tf2_ros|rosbag2|launch_testing|ament_cmake_gtest' || true
  ros2 topic echo --help 2>&1 | grep -E 'qos|once' || true
  ros2 bag --help 2>&1 | head -20 || true
  python3 -c 'import launch_testing; print("launch_testing import OK")' 2>&1 || true
} > "$RUN/probe.txt" 2>&1
cat "$RUN/probe.txt"

(cd ch16_ws && bash tools/check.sh) > "$RUN/check.log" 2>&1 \
  && note "PASS D-06 rules tests (check.sh)" || { note "FAIL D-06 rules tests (check.sh)"; failed=1; }
(cd ch16_ws && colcon build --symlink-install) > "$RUN/build.log" 2>&1 \
  && note "PASS colcon build" || { note "FAIL colcon build"; failed=1; }
set +u; source ch16_ws/install/local_setup.bash; set -u
ros2 pkg executables ch16_basic > "$RUN/executables.txt" 2>&1 || true
cat "$RUN/executables.txt"
check "executables registered" "$RUN/executables.txt" "ch16_basic fault_node"

run_bg() { local log="$1"; shift; setsid "$@" > "$log" 2>&1 & echo $!; }
stop_bg() { kill -INT -- "-$1" 2>/dev/null; sleep 1; kill -TERM -- "-$1" 2>/dev/null; sleep 1; kill -KILL -- "-$1" 2>/dev/null; wait "$1" 2>/dev/null; true; }
run_for() { local secs="$1" log="$2"; shift 2; timeout -k 2 -s INT "$secs" "$@" > "$log" 2>&1 || true; }
NS=(--ros-args -r __ns:=/ch16)

# D-06 pytest + gtest, E-05/F-05/F-06
(cd ch16_ws && PYTHONPATH="$PWD/src/ch16_basic" python3 -m pytest -q \
  src/ch16_basic/test/test_rules.py) > "$RUN/pytest.log" 2>&1 \
  && note "PASS D-06 pytest" || { note "FAIL D-06 pytest"; failed=1; }
(cd ch16_ws && colcon test --packages-select ch16_safety_cpp \
  && colcon test-result --verbose) > "$RUN/gtest.log" 2>&1 \
  && note "PASS D-06 gtest (colcon test)" || { note "FAIL D-06 gtest (colcon test)"; failed=1; }
python3 - >> "$RUN/summary.txt" <<'PYEOF'
import sys
sys.path.insert(0, "ch16_ws/src/ch16_basic")
from ch16_basic.rules import compute_stop_distance
wrong = lambda v, a: v / (2.0 * a)
ok = abs(wrong(1.0, 2.0) - compute_stop_distance(1.0, 2.0)) < 1e-9 \
    and abs(wrong(2.0, 2.0) - compute_stop_distance(2.0, 2.0)) > 1e-9 \
    and compute_stop_distance(2.0, 2.0) == 1.0
print(f"{'PASS' if ok else 'FAIL'} E-05/F-05 wrong formula passes v=1, caught at v=2")
PYEOF
grep -q "PASS E-05" "$RUN/summary.txt" || failed=1

# D-07 launch_testing (심화): 불가 시 HOLD
if python3 -c 'import launch_testing' >/dev/null 2>&1; then
  (cd ch16_ws && timeout -k 5 -s INT 120 python3 -m pytest -v \
    src/ch16_basic/test/test_integration.py) > "$RUN/integration.log" 2>&1 \
    && note "PASS D-07 launch_testing integration" \
    || note "HOLD D-07 launch_testing integration failed (see integration.log)"
else
  note "HOLD D-07 launch_testing unavailable"
fi
note "EVIDENCE D-07 tail: $(tail -n 6 "$RUN/integration.log" 2>/dev/null | tr "\n" " ")"

# D-01/E-01/F-01 기준 흐름과 발행자 종료 전후
pub=$(run_bg "$RUN/d01_pub.log" ros2 run ch16_basic signal_publisher "${NS[@]}")
lis=$(run_bg "$RUN/d01_listener.log" ros2 run ch16_basic listener "${NS[@]}")
sleep 4
ros2 topic list --help > "$RUN/topic_list_help.txt" 2>&1 || true
for attempt in 1 2 3; do
  ros2 daemon stop >/dev/null 2>&1 || true; sleep 2
  run_for 10 "$RUN/d01_topic_list.txt" ros2 topic list --no-daemon
  grep -q "/ch16/signal" "$RUN/d01_topic_list.txt" && break
done
run_for 10 "$RUN/d01_echo.txt" ros2 topic echo --once /ch16/signal std_msgs/msg/String
grep -q "data: signal=" "$RUN/d01_echo.txt" || run_for 10 "$RUN/d01_echo.txt" ros2 topic echo --once /ch16/signal std_msgs/msg/String
run_for 6 "$RUN/d01_hz.txt" ros2 topic hz /ch16/signal
grep -q "average rate" "$RUN/d01_hz.txt" || run_for 6 "$RUN/d01_hz.txt" ros2 topic hz /ch16/signal
run_for 5 "$RUN/d01_node_info.txt" ros2 node info /ch16/signal_publisher
check "D-01 topic exists" "$RUN/d01_topic_list.txt" "/ch16/signal"
check "D-01 echo content" "$RUN/d01_echo.txt" "data: signal="
check "D-01 hz output" "$RUN/d01_hz.txt" "average rate"
check "D-01 node info publisher" "$RUN/d01_node_info.txt" "/ch16/signal"
before=$(count_in "$RUN/d01_listener.log" "RECEIVED")
stop_bg "$pub"; sleep 2
mid=$(count_in "$RUN/d01_listener.log" "RECEIVED")
sleep 3
after=$(count_in "$RUN/d01_listener.log" "RECEIVED")
note "EVIDENCE E-01 received before_kill=$before after_kill_settle=$mid after_3s=$after hz=$(grep -o 'average rate: [0-9.]*' "$RUN/d01_hz.txt" | head -1)"
if [ "$before" -ge 10 ] && [ "$after" -eq "$mid" ]; then
  note "PASS E-01/F-01 publisher death stops reception"
else
  note "FAIL E-01/F-01 publisher death stops reception"; failed=1
fi
stop_bg "$lis"; sleep 1

# D-02/E-02/F-02 Marker 표시 조건 (필드 자동 검수, 화면은 현장 검증)
marker_case() { # name, extra params...
  local name="$1"; shift
  local mp
  mp=$(run_bg "$RUN/marker_${name}.log" ros2 run ch16_basic marker_publisher \
    "${NS[@]}" -p scale:=0.5 -p alpha:=1.0 -p frame_id:=map "$@")
  sleep 2
  run_for 6 "$RUN/marker_${name}_echo.txt" ros2 topic echo --once /ch16/obstacle_marker visualization_msgs/msg/Marker
  stop_bg "$mp"; sleep 1
}
marker_case normal
check "D-02 marker frame" "$RUN/marker_normal_echo.txt" "frame_id: map"
check "D-02 marker scale" "$RUN/marker_normal_echo.txt" "x: 0.5"
check "D-02 marker alpha" "$RUN/marker_normal_echo.txt" "a: 1.0"
marker_case scale0 -p scale:=0.0
check "E-02 scale 0 injected" "$RUN/marker_scale0_echo.txt" "x: 0.0"
marker_case alpha0 -p alpha:=0.0
check "E-02 alpha 0 injected" "$RUN/marker_alpha0_echo.txt" "a: 0.0"
marker_case badframe -p frame_id:=unknown_frame
check "E-02 frame mismatch injected" "$RUN/marker_badframe_echo.txt" "frame_id: unknown_frame"
marker_case lifetime -p lifetime_sec:=0.5
check "E-02 lifetime injected" "$RUN/marker_lifetime_echo.txt" "nanosec: 5"
mp=$(run_bg "$RUN/marker_qos.log" ros2 run ch16_basic marker_publisher \
  "${NS[@]}" -p scale:=0.5 -p reliability:=best_effort)
sleep 2
run_for 6 "$RUN/marker_qos_echo.txt" ros2 topic echo --once \
  --qos-reliability reliable /ch16/obstacle_marker visualization_msgs/msg/Marker
stop_bg "$mp"; sleep 1
if grep -q "frame_id" "$RUN/marker_qos_echo.txt"; then
  note "FAIL E-02 QoS mismatch blocks reception"; failed=1
else
  note "PASS E-02 QoS mismatch blocks reception"
fi

# 정적 TF + RViz2 설정 형식 (화면 표시는 NOT_RUN)
tf1=$(run_bg "$RUN/tf1.log" ros2 run tf2_ros static_transform_publisher \
  --x 0 --y 0 --z 0 --roll 0 --pitch 0 --yaw 0 \
  --frame-id map --child-frame-id base_link)
tf2=$(run_bg "$RUN/tf2.log" ros2 run tf2_ros static_transform_publisher \
  --x 0.3 --y 0 --z 0.2 --roll 0 --pitch 0 --yaw 0 \
  --frame-id base_link --child-frame-id lidar_link)
sleep 2
run_for 6 "$RUN/tf_echo.txt" ros2 run tf2_ros tf2_echo map lidar_link
check "static TF map->lidar_link" "$RUN/tf_echo.txt" "Translation"
stop_bg "$tf1"; stop_bg "$tf2"; sleep 1
RVIZ_CFG="$(ros2 pkg prefix ch16_basic)/share/ch16_basic/config/ch16.rviz"
check "RViz2 config fixed frame" "$RVIZ_CFG" "Fixed Frame: map"
check "RViz2 config marker topic" "$RVIZ_CFG" "/ch16/obstacle_marker"

# D-03/E-03/F-03 rosbag 기록·재생
pub=$(run_bg "$RUN/bag_pub.log" ros2 run ch16_basic signal_publisher "${NS[@]}")
sleep 2
run_for 6 "$RUN/bag_record.log" ros2 bag record -o "$RUN/bag_signal" /ch16/signal
cat > "$RUN/bag_override.yaml" <<'YAML'
/ch16/signal:
  history: keep_last
  depth: 10
  reliability: reliable
  durability: transient_local
YAML
run_for 6 "$RUN/bag_record_override.log" ros2 bag record \
  --qos-profile-overrides-path "$RUN/bag_override.yaml" \
  -o "$RUN/bag_signal_override" /ch16/signal
stop_bg "$pub"; sleep 1
ros2 bag info "$RUN/bag_signal" > "$RUN/bag_info.txt" 2>&1 || true
ros2 bag info "$RUN/bag_signal_override" > "$RUN/bag_info_override.txt" 2>&1 || true
cat "$RUN/bag_info.txt"
lis=$(run_bg "$RUN/bag_listener.log" ros2 run ch16_basic listener "${NS[@]}")
sleep 2
run_for 15 "$RUN/bag_play.log" ros2 bag play "$RUN/bag_signal"
sleep 1; stop_bg "$lis"; sleep 1
python3 - "$RUN" >> "$RUN/summary.txt" <<'PYEOF'
import pathlib, re, sys
run = pathlib.Path(sys.argv[1])
def bag_count(name):
    text = (run / name).read_text(errors="replace")
    m = re.search(r"Count:\s*(\d+)", text) or re.search(r"Messages:\s*(\d+)", text)
    return int(m.group(1)) if m else -1
def storage(name):
    text = (run / name).read_text(errors="replace")
    m = re.search(r"Storage id:\s*(\S+)", text)
    files = sorted(p.name for p in (run / "bag_signal").glob("*")) if (run / "bag_signal").exists() else []
    return (m.group(1) if m else "?"), files
recorded = bag_count("bag_info.txt")
override = bag_count("bag_info_override.txt")
played = (run / "bag_listener.log").read_text(errors="replace").count("RECEIVED")
sid, files = storage("bag_info.txt")
ok = recorded >= 1 and played >= 1 and override == 0
print(f"{'PASS' if ok else 'FAIL'} D-03/E-03/F-03 bag recorded={recorded} "
      f"override_durability={override} played_received={played} "
      f"storage_id={sid} files={files}")
PYEOF
grep -q "PASS D-03" "$RUN/summary.txt" || failed=1
# 재생 시계 조건은 수신 건수를 기록만 한다 (평범한 구독자는 시계 무관 수신 가능)
lis=$(run_bg "$RUN/bag_clock_listener.log" ros2 run ch16_basic listener \
  "${NS[@]}" -p use_sim_time:=true)
sleep 2
run_for 15 "$RUN/bag_play_clock.log" ros2 bag play --clock "$RUN/bag_signal"
sleep 1; stop_bg "$lis"; sleep 1
note "EVIDENCE E-03 clock play received=$(count_in "$RUN/bag_clock_listener.log" RECEIVED)"

# D-04/E-04/F-04 예외 처리 유무와 안전 정지
echo_pid=$(run_bg "$RUN/cmd_handled_echo.txt" ros2 topic echo /ch16/cmd_synth geometry_msgs/msg/Twist)
sleep 2
fault=$(run_bg "$RUN/fault_handled.log" ros2 run ch16_basic fault_node \
  "${NS[@]}" -p handle_exception:=true -p fault_after_sec:=2.0)
sleep 6
if pgrep -f "ch16_basic/fault_node" >/dev/null; then alive=yes; else alive=no; fi
check "D-04 handled fault marker" "$RUN/fault_handled.log" "FAULT_HANDLED stop=0.0"
check "D-04 handled ERROR log" "$RUN/fault_handled.log" "FAULT handled"
note "EVIDENCE E-04 handled alive=$alive last_cmd_x=$(grep 'x:' "$RUN/cmd_handled_echo.txt" | tail -1)"
if [ "$alive" = yes ] && grep -q "x: 0.0" "$RUN/cmd_handled_echo.txt"; then
  note "PASS E-04 handled survives with stop command"
else
  note "FAIL E-04 handled survives with stop command"; failed=1
fi
stop_bg "$fault"; stop_bg "$echo_pid"; sleep 1

echo_pid=$(run_bg "$RUN/cmd_unhandled_echo.txt" ros2 topic echo /ch16/cmd_synth geometry_msgs/msg/Twist)
sleep 2
fault=$(run_bg "$RUN/fault_unhandled.log" ros2 run ch16_basic fault_node \
  "${NS[@]}" -p handle_exception:=false -p fault_after_sec:=2.0)
exited=no
for _ in 1 2 3 4 5 6 7 8 9 10; do
  if ! pgrep -f "ch16_basic/fault_node" >/dev/null; then exited=yes; break; fi
  sleep 1
done
note "EVIDENCE E-04 unhandled exited=$exited last_cmd_x=$(grep 'x:' "$RUN/cmd_unhandled_echo.txt" | tail -1)"
tail -n 15 "$RUN/fault_unhandled.log" || true
if [ "$exited" = yes ]; then
  note "PASS E-04/F-04 unhandled fault terminates node"
else
  note "FAIL E-04/F-04 unhandled fault terminates node"; failed=1
  stop_bg "$fault"
fi
stop_bg "$echo_pid"; sleep 1

# D-05 로그 레벨 운용
pub=$(run_bg "$RUN/log_pub.log" ros2 run ch16_basic signal_publisher "${NS[@]}")
lis=$(run_bg "$RUN/log_debug.log" ros2 run ch16_basic listener \
  "${NS[@]}" --log-level debug)
sleep 3; stop_bg "$lis"
lis=$(run_bg "$RUN/log_default.log" ros2 run ch16_basic listener "${NS[@]}")
sleep 3; stop_bg "$lis"; stop_bg "$pub"; sleep 1
debug_lines=$(count_in "$RUN/log_debug.log" "DEBUG")
default_lines=$(count_in "$RUN/log_default.log" "DEBUG")
note "EVIDENCE D-05 debug_lines=$debug_lines default_debug_lines=$default_lines"
if [ "$debug_lines" -ge 1 ] && [ "$default_lines" -eq 0 ]; then
  note "PASS D-05 log level debug vs default"
else
  note "FAIL D-05 log level debug vs default"; failed=1
fi
run_for 5 "$RUN/service_list.txt" ros2 service list
note "EVIDENCE D-05 logger services: $(grep -c logger "$RUN/service_list.txt" || true) listed"

note "NOT_RUN GUI screens (RViz2/rqt) - field verification checklist"
residual=$(pgrep -fc "ch16_basic/(signal_publisher|listener|marker_publisher|fault_node)" || true)
note "EVIDENCE residual ch16 processes=$residual"

echo "===== summary ====="; cat "$RUN/summary.txt"
python3 - "$RUN" <<'PYEOF'
import pathlib, sys
run = pathlib.Path(sys.argv[1])
text = (run / "summary.txt").read_text()
for name in ("fault_handled.log", "cmd_handled_echo.txt",
             "fault_unhandled.log", "cmd_unhandled_echo.txt",
             "d01_topic_list.txt", "d01_echo.txt", "integration.log"):
    p = run / name
    if p.exists():
        text += f"\n--- {name} ---\n" + p.read_text(errors="replace")[:1200]
enc = text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
print(f"::notice title=CH16 summary::{enc}")
PYEOF
for f in check.log build.log executables.txt pytest.log; do
  echo "===== $f ====="; tail -n 30 "$RUN/$f" 2>/dev/null || true
done
if (( failed )); then note "CI HOLD: $RUN"; exit 1; fi
note "CI PASS: $RUN"
