#!/usr/bin/env bash
# CH14 TF2 실습 CI 검수: colcon 빌드와 TF broadcast/lookup을 실제로 확인한다.
# 리포지토리 루트에서 실행한다. ch14_ws/ 가 루트에 있다고 가정한다.
set -u
cd "$(dirname "$0")/.."
RUN="results/ci_ch14_$(date -u +%Y%m%dT%H%M%SZ)_$$"
mkdir -p "$RUN"
failed=0
note() { printf '%s\n' "$*" | tee -a "$RUN/summary.txt"; }
check() { # check <이름> <파일> <패턴>
  if grep -q "$3" "$2"; then note "PASS $1"; else note "FAIL $1 (pattern: $3)"; failed=1; fi
}

note "start verify_ch14"
set +u; source /opt/ros/jazzy/setup.bash; set -u
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-44}"
export PYTHONUNBUFFERED=1
note "ROS_DISTRO=$ROS_DISTRO DOMAIN=$ROS_DOMAIN_ID SHA=${GITHUB_SHA:-local}"

# 0. ROS 없는 규칙 테스트 + 빌드
(cd ch14_ws && bash tools/check.sh) > "$RUN/check.log" 2>&1 \
  && note "PASS rules tests" || { note "FAIL rules tests"; failed=1; }
(cd ch14_ws && colcon build --symlink-install) > "$RUN/build.log" 2>&1 \
  && note "PASS colcon build" || { note "FAIL colcon build"; failed=1; }
set +u; source ch14_ws/install/local_setup.bash; set -u
ros2 pkg executables ch14_basic ch14_time > "$RUN/executables.txt" 2>&1

run_bg() { local log="$1"; shift; setsid "$@" > "$log" 2>&1 & echo $!; }
stop_bg() { kill -INT -- "-$1" 2>/dev/null; sleep 1; kill -TERM -- "-$1" 2>/dev/null; wait "$1" 2>/dev/null; true; }
run_for() { local secs="$1" log="$2"; shift 2; timeout -k 2 -s INT "$secs" "$@" > "$log" 2>&1 || true; }

# 1. 고정 pose 트리: 점 변환, tf2_echo, 실패 재현
pub=$(run_bg "$RUN/tree_fixed.log" ros2 run ch14_basic tree_broadcaster --mode fixed --x 1 --y 2 --yaw-deg 90)
sleep 2
run_for 8 "$RUN/point_lookup.log" ros2 run ch14_basic point_lookup --target map --source lidar_link --px 2.3 --py 0
run_for 5 "$RUN/tf2_echo.log" ros2 run tf2_ros tf2_echo map lidar_link
run_for 8 "$RUN/lookup_fail.log" ros2 run ch14_basic point_lookup --target map --source no_such_frame
static_pid=$(run_bg "$RUN/static_pub.log" ros2 run tf2_ros static_transform_publisher --x 0.1 --y 0 --z 0.1 --yaw 0 --pitch 0 --roll 0 --frame-id base_link --child-frame-id sensor_link)
sleep 2
run_for 8 "$RUN/sensor_lookup.log" ros2 run ch14_basic point_lookup --target map --source sensor_link --px 0 --py 0
stop_bg "$static_pid"
stop_bg "$pub"
check "point lookup result" "$RUN/point_lookup.log" "RESULT target=map source=lidar_link x=1.00 y=4.60"
check "tf2_echo shows translation" "$RUN/tf2_echo.log" "Translation:"
check "lookup failure reproduced" "$RUN/lookup_fail.log" "LOOKUP_FAILED"
check "static transform publisher frame lookup" "$RUN/sensor_lookup.log" "RESULT target=map source=sensor_link"

# 2. 이동 모드: 측정 시점 vs 현재 시점
pub=$(run_bg "$RUN/tree_moving.log" ros2 run ch14_basic tree_broadcaster --mode moving)
sleep 1
run_for 12 "$RUN/time_compare.log" ros2 run ch14_time time_compare
stop_bg "$pub"
check "time compare diff printed" "$RUN/time_compare.log" "DIFF="
python3 - "$RUN/time_compare.log" >> "$RUN/summary.txt" <<'PYEOF'
import re, sys, pathlib
text = pathlib.Path(sys.argv[1]).read_text(errors='replace')
m = re.search(r'DIFF=([0-9.]+)', text)
if m and abs(float(m.group(1)) - 1.0) <= 0.25:
    print(f"PASS time compare diff within tolerance diff={m.group(1)}")
else:
    print(f"FAIL time compare diff diff={m.group(1) if m else 'none'}")
    sys.exit(0)
PYEOF
grep -q "PASS time compare diff within tolerance" "$RUN/summary.txt" || failed=1

echo "===== summary ====="; cat "$RUN/summary.txt"
python3 - "$RUN" <<'PYEOF'
import pathlib, sys
run = pathlib.Path(sys.argv[1])
text = (run / 'summary.txt').read_text()
for name in ('point_lookup.log', 'time_compare.log', 'lookup_fail.log', 'tf2_echo.log'):
    text += f"\n--- {name} ---\n" + (run / name).read_text(errors='replace')[:1500]
enc = text.replace('%','%25').replace('\r','%0D').replace('\n','%0A')
print(f"::notice title=CH14 summary::{enc}")
PYEOF
for f in check.log build.log executables.txt point_lookup.log sensor_lookup.log time_compare.log; do
  echo "===== $f ====="; cat "$RUN/$f" 2>/dev/null || true
done
if (( failed )); then note "CI HOLD: $RUN"; exit 1; fi
note "CI PASS: $RUN"
