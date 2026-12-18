#!/usr/bin/env bash
# CH15 Lifecycle/Composition 실습 CI 검수 (Jazzy 컨테이너, 리포지토리 루트 실행)
set -u
cd "$(dirname "$0")/.."
RUN="results/ci_ch15_$(date -u +%Y%m%dT%H%M%SZ)_$$"
mkdir -p "$RUN"
failed=0
note() { printf '%s\n' "$*" | tee -a "$RUN/summary.txt"; }
check() { if grep -q "$3" "$2"; then note "PASS $1"; else note "FAIL $1 (pattern: $3)"; failed=1; fi }
note "start verify_ch15"
set +u; source /opt/ros/jazzy/setup.bash; set -u
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-45}"
export PYTHONUNBUFFERED=1
note "ROS_DISTRO=$ROS_DISTRO DOMAIN=$ROS_DOMAIN_ID SHA=${GITHUB_SHA:-local}"

# E-01 source 전: 패키지를 찾지 못해야 한다
if env -i HOME=/tmp PATH="$PATH" bash -c 'source /opt/ros/jazzy/setup.bash; ros2 pkg prefix ch15_basic' > "$RUN/source_before.log" 2>&1; then
  note "FAIL E-01 source-before unexpectedly found package"; failed=1
else
  note "PASS E-01 source-before package not found"
fi

(cd ch15_ws && bash tools/check.sh) > "$RUN/check.log" 2>&1 \
  && note "PASS rules tests" || { note "FAIL rules tests"; failed=1; }
(cd ch15_ws && colcon build --symlink-install) > "$RUN/build.log" 2>&1 \
  && note "PASS colcon build" || { note "FAIL colcon build"; failed=1; }
python3 - "$RUN/build.log" >> "$RUN/summary.txt" <<'PYEOF'
import pathlib, sys
lines = pathlib.Path(sys.argv[1]).read_text(errors='replace').splitlines()
def first(pat):
    return next((i for i,l in enumerate(lines) if pat in l), None)
a = first("Finished <<< ch15_interfaces"); b = first("Starting >>> ch15_basic")
if a is not None and b is not None and a < b:
    print(f"PASS D-01 build order interfaces_finished={a} basic_started={b}")
else:
    print(f"FAIL D-01 build order interfaces_finished={a} basic_started={b}")
PYEOF
grep -q "PASS D-01 build order" "$RUN/summary.txt" || failed=1

set +u; source ch15_ws/install/local_setup.bash; set -u
ros2 pkg prefix ch15_basic > "$RUN/source_after.log" 2>&1 \
  && note "PASS E-01 source-after package found" || { note "FAIL E-01 source-after"; failed=1; }
{ ros2 pkg executables ch15_basic; ros2 pkg executables ch15_components; } > "$RUN/executables.txt" 2>&1
check "E-04 talker executable registered" "$RUN/executables.txt" "ch15_basic talker"
check "E-04 component executable registered" "$RUN/executables.txt" "talker_component_node"

run_bg() { local log="$1"; shift; setsid "$@" > "$log" 2>&1 & echo $!; }
stop_bg() { kill -INT -- "-$1" 2>/dev/null; sleep 1; kill -TERM -- "-$1" 2>/dev/null; wait "$1" 2>/dev/null; true; }

# D-02 기준 실행
lis=$(run_bg "$RUN/listener.log" ros2 run ch15_basic listener)
tal=$(run_bg "$RUN/talker.log" ros2 run ch15_basic talker)
sleep 4; stop_bg "$tal"; stop_bg "$lis"
check "D-02 baseline received" "$RUN/listener.log" "RECEIVED data=hello"

# D-03 launch + YAML 파라미터
lp=$(run_bg "$RUN/launch_demo.log" ros2 launch ch15_basic demo.launch.py)
sleep 5
ros2 param get /talker message_prefix > "$RUN/param_get.log" 2>&1 || true
stop_bg "$lp"; sleep 1
check "D-03 launch yaml message received" "$RUN/launch_demo.log" "RECEIVED data=from-yaml"
check "D-03 param get from-yaml" "$RUN/param_get.log" "from-yaml"

# D-04/E-02 네임스페이스
mp=$(run_bg "$RUN/launch_multi.log" ros2 launch ch15_basic multi.launch.py)
sleep 5
ros2 topic list > "$RUN/topic_list.log" 2>&1 || true
stop_bg "$mp"; sleep 1
check "E-02 robot1 topic separated" "$RUN/topic_list.log" "^/robot1/chatter$"
check "E-02 robot2 topic separated" "$RUN/topic_list.log" "^/robot2/chatter$"

# D-05/E-03/F-04 lifecycle
lc=$(run_bg "$RUN/lifecycle.log" ros2 run ch15_basic lifecycle_talker)
lis=$(run_bg "$RUN/lifecycle_listener.log" ros2 run ch15_basic listener --ros-args -p topic:=lifecycle_chatter)
sleep 3
ros2 lifecycle set /lifecycle_talker activate > "$RUN/lc_invalid.log" 2>&1 || true
ros2 lifecycle get /lifecycle_talker > "$RUN/lc_state0.log" 2>&1 || true
ros2 lifecycle set /lifecycle_talker configure > "$RUN/lc_configure.log" 2>&1 || true
sleep 1
ros2 lifecycle get /lifecycle_talker > "$RUN/lc_state1.log" 2>&1 || true
sleep 2
before=$(grep -c "RECEIVED" "$RUN/lifecycle_listener.log" || true)
ros2 lifecycle set /lifecycle_talker activate > "$RUN/lc_activate.log" 2>&1 || true
sleep 3
ros2 lifecycle get /lifecycle_talker > "$RUN/lc_state2.log" 2>&1 || true
active_count=$(grep -c "RECEIVED" "$RUN/lifecycle_listener.log" || true)
ros2 lifecycle set /lifecycle_talker deactivate > "$RUN/lc_deactivate.log" 2>&1 || true
sleep 1
mid=$(grep -c "RECEIVED" "$RUN/lifecycle_listener.log" || true)
sleep 2
after=$(grep -c "RECEIVED" "$RUN/lifecycle_listener.log" || true)
ros2 lifecycle set /lifecycle_talker cleanup > "$RUN/lc_cleanup.log" 2>&1 || true
sleep 1
ros2 lifecycle get /lifecycle_talker > "$RUN/lc_state3.log" 2>&1 || true
ros2 lifecycle set /lifecycle_talker shutdown > "$RUN/lc_shutdown.log" 2>&1 || true
sleep 1
ros2 lifecycle get /lifecycle_talker > "$RUN/lc_state4.log" 2>&1 || true
stop_bg "$lis"; stop_bg "$lc"
note "lifecycle counts inactive=$before active=$active_count after_deactivate_mid=$mid after_deactivate=$after"
check "F-04 invalid transition keeps unconfigured" "$RUN/lc_state0.log" "unconfigured"
check "D-05 configure to inactive" "$RUN/lc_state1.log" "inactive"
check "D-05 activate to active" "$RUN/lc_state2.log" "active"
check "D-05 cleanup to unconfigured" "$RUN/lc_state3.log" "unconfigured"
check "D-05 shutdown to finalized" "$RUN/lc_state4.log" "finalized"
if [ "$before" -eq 0 ] && [ "$active_count" -ge 1 ]; then note "PASS E-03 inactive silent, active publishes"; else note "FAIL E-03 counts before=$before active=$active_count"; failed=1; fi
if [ "$after" -eq "$mid" ]; then note "PASS D-05 deactivate stops publishing"; else note "FAIL D-05 deactivate mid=$mid after=$after"; failed=1; fi

# D-06/E-05 composition
cont=$(run_bg "$RUN/container.log" ros2 run rclcpp_components component_container)
sleep 3
ros2 component load /ComponentManager ch15_components ch15_components::ListenerComponent > "$RUN/comp_load1.log" 2>&1 || true
ros2 component load /ComponentManager ch15_components ch15_components::TalkerComponent > "$RUN/comp_load2.log" 2>&1 || true
sleep 3
ros2 component list > "$RUN/comp_list.log" 2>&1 || true
stop_bg "$cont"
check "D-06 component listener loaded" "$RUN/comp_list.log" "component_listener"
check "D-06 component talker loaded" "$RUN/comp_list.log" "component_talker"
check "E-05 composed message received" "$RUN/container.log" "RECEIVED data=component"

echo "===== summary ====="; cat "$RUN/summary.txt"
python3 - "$RUN" <<'PYEOF'
import pathlib, sys
run = pathlib.Path(sys.argv[1])
text = (run / 'summary.txt').read_text()
for name in ('executables.txt','topic_list.log','lifecycle.log','comp_list.log'):
    p = run / name
    if p.exists(): text += f"\n--- {name} ---\n" + p.read_text(errors='replace')[:1200]
enc = text.replace('%','%25').replace('\r','%0D').replace('\n','%0A')
print(f"::notice title=CH15 summary::{enc}")
PYEOF
for f in check.log build.log executables.txt launch_demo.log topic_list.log lifecycle.log container.log; do
  echo "===== $f ====="; cat "$RUN/$f" 2>/dev/null || true
done
if (( failed )); then note "CI HOLD: $RUN"; exit 1; fi
note "CI PASS: $RUN"
