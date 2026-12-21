#!/usr/bin/env bash
# CH13 QoS 실습 CI 검수: colcon 빌드와 DDS 송수신을 실제로 확인한다.
# 리포지토리 루트에서 실행한다. ch13_cpp_ws/ 가 루트에 있다고 가정한다.
set -u
cd "$(dirname "$0")/.."
RUN="results/ci_ch13_cpp_main_$(date -u +%Y%m%dT%H%M%SZ)_$$"
mkdir -p "$RUN"
failed=0
note() { printf '%s\n' "$*" | tee -a "$RUN/summary.txt"; }
check() { # check <이름> <파일> <패턴>
  if grep -q "$3" "$2"; then note "PASS $1"; else note "FAIL $1 (pattern: $3)"; failed=1; fi
}

note "start verify_ch13_cpp_main"
set +u; source /opt/ros/jazzy/setup.bash; set -u
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-42}"
export PYTHONUNBUFFERED=1
note "ROS_DISTRO=$ROS_DISTRO DOMAIN=$ROS_DOMAIN_ID SHA=${GITHUB_SHA:-local}"

# 0. ROS 없는 규칙 테스트 + 빌드
(cd ch13_cpp_ws && bash tools/check.sh) > "$RUN/check.log" 2>&1 \
  && note "PASS rules tests" || { note "FAIL rules tests"; failed=1; }
(cd ch13_cpp_ws && colcon build --symlink-install) > "$RUN/build.log" 2>&1 \
  && note "PASS colcon build" || { note "FAIL colcon build"; failed=1; }
set +u; source ch13_cpp_ws/install/local_setup.bash; set -u
for p in ch13_basic ch13_state ch13_watchdog; do ros2 pkg executables $p; done > "$RUN/executables.txt" 2>&1

run_bg() { # run_bg <로그파일> <명령...>
  local log="$1"; shift
  setsid "$@" > "$log" 2>&1 &
  echo $!
}
stop_bg() { kill -INT -- "-$1" 2>/dev/null; sleep 1; kill -TERM -- "-$1" 2>/dev/null; wait "$1" 2>/dev/null; true; }
run_for() { # run_for <초> <로그파일> <명령...>
  local secs="$1" log="$2"; shift 2
  timeout -k 2 -s INT "$secs" "$@" > "$log" 2>&1 || true
}

# 1. 기초: Best-Effort 발행 vs Reliable/Best-Effort 구독
pub=$(run_bg "$RUN/sensor_pub.log" ros2 run ch13_basic sensor_pub)
sleep 2
run_for 5 "$RUN/sensor_sub_reliable.log" ros2 run ch13_basic sensor_sub reliable
ros2 topic info /ch13/scan_summary --verbose > "$RUN/topic_info.txt" 2>&1 || true
run_for 5 "$RUN/sensor_sub_best_effort.log" ros2 run ch13_basic sensor_sub best_effort
stop_bg "$pub"
check "reliable sub receives 0" "$RUN/sensor_sub_reliable.log" "DONE received=0"
check "best_effort sub receives" "$RUN/sensor_sub_best_effort.log" "DONE received=[1-9]"
if grep -q "INCOMPATIBLE_QOS" "$RUN/sensor_sub_reliable.log"; then
  note "EVIDENCE incompatible_qos event printed"
else
  note "EVIDENCE incompatible_qos event NOT printed"
fi

# 2. 중급: Transient Local 늦은 접속
pub=$(run_bg "$RUN/state_pub.log" ros2 run ch13_state state_pub)
sleep 2
run_for 5 "$RUN/state_sub_volatile.log" ros2 run ch13_state state_sub volatile
run_for 5 "$RUN/state_sub_transient.log" ros2 run ch13_state state_sub transient_local
stop_bg "$pub"
check "volatile late sub receives 0" "$RUN/state_sub_volatile.log" "DONE received=0"
check "transient_local late sub receives 1" "$RUN/state_sub_transient.log" "DONE received=1"

# 3. 심화: Deadline 침묵 감지
sub=$(run_bg "$RUN/watchdog_sub.log" ros2 run ch13_watchdog watchdog_sub)
sleep 1
run_for 10 "$RUN/heartbeat_pub.log" ros2 run ch13_watchdog heartbeat_pub --stop-after 3
stop_bg "$sub"
check "heartbeat stopped" "$RUN/heartbeat_pub.log" "STOPPED"
check "deadline missed detected" "$RUN/watchdog_sub.log" "DEADLINE_MISSED"
check "watchdog done missed>=1" "$RUN/watchdog_sub.log" "missed=[1-9]"

echo "===== summary ====="; cat "$RUN/summary.txt"
python3 - "$RUN" <<'PYEOF'
import pathlib, sys
run = pathlib.Path(sys.argv[1])
text = (run / 'summary.txt').read_text()
for name in ('watchdog_sub.log', 'heartbeat_pub.log', 'topic_info.txt'):
    text += f"\n--- {name} ---\n" + (run / name).read_text(errors='replace')
enc = text.replace('%','%25').replace('\r','%0D').replace('\n','%0A')
print(f"::notice title=CH13 CPP main summary::{enc}")
PYEOF
for f in check.log build.log executables.txt topic_info.txt sensor_sub_reliable.log sensor_sub_best_effort.log state_sub_volatile.log state_sub_transient.log heartbeat_pub.log watchdog_sub.log; do
  echo "===== $f ====="; cat "$RUN/$f" 2>/dev/null || true
done
if (( failed )); then note "CI HOLD: $RUN"; exit 1; fi
note "CI PASS: $RUN"
