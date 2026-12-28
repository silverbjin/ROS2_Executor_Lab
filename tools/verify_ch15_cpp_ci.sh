#!/usr/bin/env bash
# CH15 C++판(본편+심화) CI 검수: Python판과 동일 거동을 판정한다.
# 리포지토리 루트에서 실행한다. ch15_cpp_ws/와 ch15_adv_cpp_ws/가 루트에 있다.
# Solution은 이 브랜치에 포함하지 않는다.
set -u
cd "$(dirname "$0")/.."
RUN="results/ci_ch15_cpp_$(date -u +%Y%m%dT%H%M%SZ)_$$"
mkdir -p "$RUN"
failed=0
note() { printf '%s\n' "$*" | tee -a "$RUN/summary.txt"; }
check() { if grep -q "$3" "$2"; then note "PASS $1"; else note "FAIL $1 (pattern: $3)"; failed=1; fi; }

note "start verify_ch15_cpp"
set +u; source /opt/ros/jazzy/setup.bash; set -u
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-57}"
note "ROS_DISTRO=$ROS_DISTRO DOMAIN=$ROS_DOMAIN_ID SHA=${GITHUB_SHA:-local}"

run_bg() { local log="$1"; shift; setsid "$@" > "$log" 2>&1 & echo $!; }
stop_bg() { kill -INT -- "-$1" 2>/dev/null; sleep 1; kill -TERM -- "-$1" 2>/dev/null; sleep 1; kill -KILL -- "-$1" 2>/dev/null; wait "$1" 2>/dev/null; true; }
run_for() { local secs="$1" log="$2"; shift 2; timeout -k 2 -s INT "$secs" "$@" > "$log" 2>&1 || true; }
wait_grep() {
  local i=0
  while [ "$i" -lt "$3" ]; do grep -q "$2" "$1" 2>/dev/null && return 0; sleep 1; i=$((i+1)); done
  grep -q "$2" "$1" 2>/dev/null
}

# ---- 빌드 + gtest (본편·심화) ----
(cd ch15_cpp_ws && bash tools/check.sh) > "$RUN/check_main.log" 2>&1 \
  && note "PASS main rules gtest" || { note "FAIL main rules gtest"; failed=1; }
(cd ch15_cpp_ws && colcon build --symlink-install) > "$RUN/build_main.log" 2>&1 \
  && note "PASS main colcon build" || { note "FAIL main colcon build"; failed=1; }
(cd ch15_adv_cpp_ws && bash tools/check.sh) > "$RUN/check_adv.log" 2>&1 \
  && note "PASS adv rules gtest" || { note "FAIL adv rules gtest"; failed=1; }
(cd ch15_adv_cpp_ws && colcon build --symlink-install) > "$RUN/build_adv.log" 2>&1 \
  && note "PASS adv colcon build" || { note "FAIL adv colcon build"; failed=1; }
set +u
source ch15_cpp_ws/install/local_setup.bash
source ch15_adv_cpp_ws/install/local_setup.bash
set -u
for pkg in ch15_basic_cpp ch15_components ch15_adv_lifecycle_cpp \
           ch15_adv_launch_cpp ch15_adv_perf ch15_adv_ops_cpp; do
  ros2 pkg executables "$pkg"
done > "$RUN/executables.txt" 2>&1
cat "$RUN/executables.txt"

# ---- 본편: demo launch (YAML 파라미터 + listener 수신) ----
lp=$(run_bg "$RUN/main_demo.log" ros2 launch ch15_basic_cpp demo.launch.py)
wait_grep "$RUN/main_demo.log" "RECEIVED data=from-yaml" 20 \
  && note "PASS main demo yaml talker->listener" \
  || { note "FAIL main demo yaml talker->listener"; failed=1; }
stop_bg "$lp"; sleep 2

# ---- 본편: multi 네임스페이스 분리 ----
lp=$(run_bg "$RUN/main_multi.log" ros2 launch ch15_basic_cpp multi.launch.py)
sleep 8
for attempt in 1 2 3 4 5; do
  run_for 15 "$RUN/main_topics.log" ros2 topic list --no-daemon
  grep -q "/robot1/chatter" "$RUN/main_topics.log" && \
    grep -q "/robot2/chatter" "$RUN/main_topics.log" && break
  sleep 2
done
check "main multi robot1 topic" "$RUN/main_topics.log" "/robot1/chatter"
check "main multi robot2 topic" "$RUN/main_topics.log" "/robot2/chatter"
stop_bg "$lp"; sleep 2

# ---- 본편: lifecycle 전이 전 과정 ----
lc=$(run_bg "$RUN/main_lifecycle.log" ros2 run ch15_basic_cpp lifecycle_talker)
sleep 6
run_for 6 "$RUN/main_lc_echo.log" ros2 topic echo /lifecycle_chatter std_msgs/msg/String
# inactive 상태에서는 발행이 없어야 한다(echo 로그에 data 없음)
if grep -q "data: lifecycle" "$RUN/main_lc_echo.log"; then
  note "FAIL main lifecycle inactive publishes"; failed=1
else
  note "PASS main lifecycle inactive no publish"
fi
for tr in configure activate deactivate cleanup; do
  for attempt in 1 2 3 4; do
    run_for 15 "$RUN/main_lc_$tr.log" ros2 lifecycle set /lifecycle_talker "$tr"
    grep -qiE "success|transitioning" "$RUN/main_lc_$tr.log" && break
    sleep 2
  done
  sleep 1
done
check "main lifecycle configure" "$RUN/main_lifecycle.log" "STATE inactive"
check "main lifecycle activate" "$RUN/main_lifecycle.log" "STATE active"
check "main lifecycle cleanup" "$RUN/main_lifecycle.log" "STATE unconfigured"
stop_bg "$lc"; sleep 2

# ---- 본편: 컴포넌트 쌍 (단독 실행 파일) ----
ct=$(run_bg "$RUN/main_comp_talker.log" ros2 run ch15_components talker_component_node)
cl=$(run_bg "$RUN/main_comp_listener.log" ros2 run ch15_components listener_component_node)
wait_grep "$RUN/main_comp_listener.log" "RECEIVED data=component" 20 \
  && note "PASS main components pair" \
  || { note "FAIL main components pair"; failed=1; }
stop_bg "$ct"; stop_bg "$cl"; sleep 2

# ---- 심화 LAB-A1 lifecycle 매니저 ----
stack=$(run_bg "$RUN/a1_stack.log" ros2 launch ch15_adv_lifecycle_cpp stack.launch.py)
sleep 4
run_for 30 "$RUN/a1_bringup.log" ros2 run ch15_adv_lifecycle_cpp lifecycle_manager --mode bringup
check "LAB-A1 bringup all active" "$RUN/a1_bringup.log" "ok=true.*verdict=ALL_ACTIVE"
run_for 30 "$RUN/a1_shutdown.log" ros2 run ch15_adv_lifecycle_cpp lifecycle_manager --mode shutdown
check "LAB-A1 shutdown reverse" "$RUN/a1_shutdown.log" "mode=shutdown ok=true.*verdict=ALL_UNCONFIGURED"
stop_bg "$stack"; sleep 2
stack=$(run_bg "$RUN/a1_stack_fail.log" ros2 launch ch15_adv_lifecycle_cpp stack.launch.py fail_node:=planner)
sleep 4
run_for 30 "$RUN/a1_fail_manager.log" ros2 run ch15_adv_lifecycle_cpp lifecycle_manager --mode bringup
check "LAB-A1 failure rollback" "$RUN/a1_fail_manager.log" "ok=false failed=planner rolled_back=sensor,perception.*verdict=ALL_UNCONFIGURED"
stop_bg "$stack"; sleep 2

# ---- 심화 LAB-A2 launch 계층화 ----
for cfg in minimal full; do
  if [ "$cfg" = minimal ]; then args="use_sensor:=false use_planner:=false"; expect="core";
  else args="use_sensor:=true use_planner:=true"; expect="core,sensor,planner"; fi
  lp=$(run_bg "$RUN/a2_${cfg}.log" ros2 launch ch15_adv_launch_cpp robot.launch.py $args)
  sleep 4
  run_for 20 "$RUN/a2_${cfg}_smoke.log" ros2 run ch15_adv_ops_cpp smoke_check --expect "$expect" --timeout 10
  check "LAB-A2 $cfg node set" "$RUN/a2_${cfg}_smoke.log" "SMOKE verdict=PASS"
  stop_bg "$lp"; sleep 2
done
if grep -q "READY node=/sensors/sensor" "$RUN/a2_minimal.log"; then
  note "FAIL LAB-A2 minimal excludes sensor"; failed=1
else
  note "PASS LAB-A2 minimal excludes sensor"
fi
check "LAB-A2 full includes sensor+planner" "$RUN/a2_full.log" "READY node=/sensors/sensor"

# ---- 심화 LAB-A3 합성 성능 (방향·비율) ----
for size_label in small large; do
  if [ "$size_label" = small ]; then size=200; count=200; rate=200.0;
  else size=2000000; count=50; rate=20.0; fi
  for mode in separate composed; do
    lp=$(run_bg "$RUN/a3_${size_label}_${mode}.log" ros2 launch ch15_adv_perf \
      "perf_${mode}.launch.py" "size_bytes:=$size" "count:=$count" "rate_hz:=$rate")
    if wait_grep "$RUN/a3_${size_label}_${mode}.log" "RESULT perf" 40; then
      note "EVIDENCE LAB-A3 $size_label $mode $(grep -o 'RESULT perf.*' "$RUN/a3_${size_label}_${mode}.log" | head -1)"
    else
      note "FAIL LAB-A3 $size_label $mode no RESULT"; failed=1
    fi
    stop_bg "$lp"; sleep 2
  done
  run_for 10 "$RUN/a3_${size_label}_check.log" ros2 run ch15_adv_ops_cpp perf_check \
    --separate "$RUN/a3_${size_label}_separate.log" \
    --composed "$RUN/a3_${size_label}_composed.log" \
    --expected "$count" --label "$size_label"
  cat "$RUN/a3_${size_label}_check.log"
  if grep -q "verdict=PASS" "$RUN/a3_${size_label}_check.log"; then
    note "PASS LAB-A3 $size_label direction $(grep -o 'ratio=[0-9.]*' "$RUN/a3_${size_label}_check.log")"
  elif grep -q "verdict=HOLD" "$RUN/a3_${size_label}_check.log"; then
    note "HOLD LAB-A3 $size_label direction not reproduced (environment variance)"
  else
    note "FAIL LAB-A3 $size_label perf check"; failed=1
  fi
done

# ---- 심화 LAB-A4 respawn + watchdog ----
lp=$(run_bg "$RUN/a4_supervised.log" ros2 launch ch15_adv_launch_cpp supervised.launch.py)
sleep 10; stop_bg "$lp"
ready=$(grep -c "READY node=/core" "$RUN/a4_supervised.log" || true)
crash=$(grep -c "PROCESS_EXIT" "$RUN/a4_supervised.log" || true)
if [ "$ready" -ge 2 ] && [ "$crash" -ge 1 ]; then
  note "PASS LAB-A4 respawn ready_count=$ready crash_count=$crash"
else
  note "FAIL LAB-A4 respawn ready_count=$ready crash_count=$crash"; failed=1
fi
wd=$(run_bg "$RUN/a4_watchdog.log" ros2 run ch15_adv_launch_cpp watchdog_node \
  --topic /core/heartbeat --timeout-sec 2 --duration 12)
sleep 2
run_for 10 "$RUN/a4_worker_crash.log" ros2 run ch15_adv_launch_cpp worker_node \
  --ros-args -r __ns:=/core -r __node:=core -p crash_after_sec:=3.0
sleep 4; stop_bg "$wd"
check "LAB-A4 watchdog safety stop" "$RUN/a4_watchdog.log" "WATCHDOG_ALARM.*action=safety_stop_published"

# ---- 심화 LAB-A5 파라미터 계층·검증 콜백 ----
LAUNCH_CFG="$(ros2 pkg prefix ch15_adv_launch_cpp)/share/ch15_adv_launch_cpp/config"
run_for 6 "$RUN/a5_yaml.log" ros2 run ch15_adv_launch_cpp worker_node --ros-args \
  --params-file "$LAUNCH_CFG/params_base.yaml" \
  --params-file "$LAUNCH_CFG/params_override.yaml"
check "LAB-A5 yaml layering override wins" "$RUN/a5_yaml.log" "READY node=/worker gain=3"
run_for 6 "$RUN/a5_site.log" ros2 run ch15_adv_launch_cpp worker_node --ros-args \
  --params-file "$LAUNCH_CFG/params_base.yaml" \
  --params-file "$LAUNCH_CFG/params_override.yaml" \
  --params-file "$LAUNCH_CFG/params_site.yaml"
check "LAB-A5 site override file wins" "$RUN/a5_site.log" "READY node=/worker gain=4.5"
wk=$(run_bg "$RUN/a5_worker.log" ros2 run ch15_adv_launch_cpp worker_node --ros-args \
  --params-file "$LAUNCH_CFG/params_base.yaml" \
  --params-file "$LAUNCH_CFG/params_override.yaml")
sleep 4
for attempt in 1 2 3 4; do
  run_for 15 "$RUN/a5_param_bad.log" ros2 param set /worker gain 99.5
  grep -q "Node not found" "$RUN/a5_param_bad.log" || break
  sleep 2
done
run_for 15 "$RUN/a5_param_good.log" ros2 param set /worker gain 3.5
run_for 15 "$RUN/a5_param_get.log" ros2 param get /worker gain
sleep 1; stop_bg "$wk"
grep -qiE "failed|rejected|not successful" "$RUN/a5_param_bad.log" \
  && note "PASS LAB-A5 invalid value rejected" || { note "FAIL LAB-A5 invalid value rejected"; failed=1; }
check "LAB-A5 valid value accepted" "$RUN/a5_param_get.log" "3.5"
check "LAB-A5 validation callback log" "$RUN/a5_worker.log" "PARAM_SET name=gain value=99.*accepted=false"

# ---- 심화 LAB-A6 빌드 측정 ----
run_for 600 "$RUN/a6_build.log" ros2 run ch15_adv_ops_cpp build_measure --ws ch15_adv_cpp_ws
cat "$RUN/a6_build.log"
check "LAB-A6 select build" "$RUN/a6_build.log" "verdict=PASS"

# ---- 심화 LAB-A7 스모크 실패 검출 + 의존성 점검 ----
run_for 20 "$RUN/a7_smoke_fail.log" ros2 run ch15_adv_ops_cpp smoke_check \
  --expect core,ghost_node --timeout 5
check "LAB-A7 smoke detects missing node" "$RUN/a7_smoke_fail.log" "SMOKE verdict=FAIL.*ghost_node"
run_for 20 "$RUN/a7_deps.log" ros2 run ch15_adv_ops_cpp deps_check --ws ch15_adv_cpp_ws
cat "$RUN/a7_deps.log"
check "LAB-A7 dependency check" "$RUN/a7_deps.log" "verdict=PASS"
note "HOLD LAB-A7 docker image build+run (field verification, Python판과 동일)"

# ---- 심화 LAB-A8 진단 ----
run_for 10 "$RUN/a8_diag_transition.log" ros2 run ch15_adv_ops_cpp diagnose --log "$RUN/a1_fail_manager.log"
run_for 10 "$RUN/a8_diag_param.log" ros2 run ch15_adv_ops_cpp diagnose --log "$RUN/a5_worker.log"
run_for 10 "$RUN/a8_diag_crash.log" ros2 run ch15_adv_ops_cpp diagnose --log "$RUN/a4_watchdog.log"
run_for 10 "$RUN/a8_diag_healthy.log" ros2 run ch15_adv_ops_cpp diagnose --log "$RUN/a1_bringup.log"
check "LAB-A8 diagnose transition" "$RUN/a8_diag_transition.log" "cause=TRANSITION_FAILURE"
check "LAB-A8 diagnose param" "$RUN/a8_diag_param.log" "cause=PARAM_REJECTED"
check "LAB-A8 diagnose crash" "$RUN/a8_diag_crash.log" "cause=PROCESS_EXIT"
check "LAB-A8 diagnose healthy" "$RUN/a8_diag_healthy.log" "cause=HEALTHY"

echo "===== summary ====="; cat "$RUN/summary.txt"
python3 - "$RUN" <<'PYEOF'
import pathlib, sys
run = pathlib.Path(sys.argv[1])
text = (run / "summary.txt").read_text()
for name in ("check_adv.log", "build_adv.log", "a1_shutdown.log",
             "a2_minimal_smoke.log", "a3_large_separate.log",
             "main_topics.log", "a6_build.log", "a7_deps.log", "a3_large_check.log",
             "a3_small_check.log", "a1_fail_manager.log",
             "main_lifecycle.log", "executables.txt"):
    p = run / name
    if p.exists():
        body = p.read_text(errors="replace")
        text += f"\n--- {name} ---\n" + body[-2500:]
enc = text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
print(f"::notice title=CH15 CPP summary::{enc}")
PYEOF
for f in check_main.log build_main.log check_adv.log build_adv.log; do
  echo "===== $f ====="; tail -n 30 "$RUN/$f" 2>/dev/null || true
done
if (( failed )); then note "CI HOLD: $RUN"; exit 1; fi
note "CI PASS: $RUN"

# R2 reverify rerun 2026-12-28 (timing flake check)
