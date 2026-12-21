#!/usr/bin/env bash
# CH14 C++판(본편+심화) CI 검수: Python판과 동일 판정식을 측정한다.
# 리포지토리 루트에서 실행한다. ch14_cpp_ws/, ch14_adv_cpp_ws/ 가 루트에 있다.
# Solution은 이 브랜치에 포함하지 않는다.
set -u
cd "$(dirname "$0")/.."
RUN="results/ci_ch14_cpp_$(date -u +%Y%m%dT%H%M%SZ)_$$"
mkdir -p "$RUN"
failed=0
note() { printf '%s\n' "$*" | tee -a "$RUN/summary.txt"; }
check() {
  if grep -q "$3" "$2"; then note "PASS $1"; else note "FAIL $1 (pattern: $3)"; failed=1; fi
}
note "start verify_ch14_cpp"
set +u; source /opt/ros/jazzy/setup.bash; set -u
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-64}"
note "ROS_DISTRO=$ROS_DISTRO DOMAIN=$ROS_DOMAIN_ID SHA=${GITHUB_SHA:-local}"
run_bg() { local log="$1"; shift; setsid "$@" > "$log" 2>&1 & echo $!; }
stop_bg() { kill -INT -- "-$1" 2>/dev/null; sleep 1; kill -TERM -- "-$1" 2>/dev/null; wait "$1" 2>/dev/null; true; }
run_for() { local secs="$1" log="$2"; shift 2; timeout -k 2 -s INT "$secs" "$@" > "$log" 2>&1 || true; }

# 0. 본편 C++ 빌드 + gtest

(cd ch14_cpp_ws && colcon build --symlink-install >/dev/null && colcon test --event-handlers console_direct+ && colcon test-result --verbose) > "$RUN/check.log" 2>&1 \
  && note "PASS main gtest" || { note "FAIL main gtest"; failed=1; }
(cd ch14_cpp_ws && colcon build --symlink-install) > "$RUN/build.log" 2>&1 \
  && note "PASS colcon build" || { note "FAIL colcon build"; failed=1; }
set +u; source ch14_cpp_ws/install/local_setup.bash; set -u
ros2 pkg executables ch14_basic ch14_time > "$RUN/executables.txt" 2>&1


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


ros2 bag --help > "$RUN/ros2_bag_help.txt" 2>&1 \
  && note "PASS ros2 bag available" || { note "FAIL ros2 bag available"; failed=1; }
[ -d /opt/ros/jazzy/share/robot_state_publisher ] \
  && note "PASS robot_state_publisher available" \
  || { note "FAIL robot_state_publisher available"; failed=1; }

# 심화 C++ 빌드 + gtest

(cd ch14_adv_cpp_ws && colcon build --symlink-install >/dev/null && colcon test --event-handlers console_direct+ && colcon test-result --verbose) > "$RUN/check.log" 2>&1 \
  && note "PASS adv gtest" || { note "FAIL adv gtest"; failed=1; }
(cd ch14_adv_cpp_ws && colcon build --symlink-install) > "$RUN/build.log" 2>&1 \
  && note "PASS colcon build" || { note "FAIL colcon build"; failed=1; }
set +u; source ch14_adv_cpp_ws/install/local_setup.bash; set -u
ros2 pkg executables ch14_adv_robot ch14_adv_calib ch14_adv_fleet ch14_adv_ops \
  > "$RUN/executables.txt" 2>&1


# LAB-A1 표준 점검
run_for 10 "$RUN/a1_good.log" ros2 run ch14_adv_robot standard_check
run_for 10 "$RUN/a1_bad.log" ros2 run ch14_adv_robot standard_check \
  --urdf adv_robot_axis_violation.urdf
check "LAB-A1 compliant urdf" "$RUN/a1_good.log" "violations=0 verdict=PASS"
check "LAB-A1 violation count" "$RUN/a1_bad.log" "violations=3 verdict=FAIL"
check "LAB-A1 violation name" "$RUN/a1_bad.log" "VIOLATION NAME:Camera_Link"
check "LAB-A1 violation axis" "$RUN/a1_bad.log" "VIOLATION AXIS:lidar_link"

# LAB-A2 URDF 트리 재현 (robot_state_publisher + 팬틸트)
pub=$(run_bg "$RUN/a2_launch.log" ros2 launch ch14_adv_robot robot.launch.py pan_deg:=30.0)
sleep 3
run_for 10 "$RUN/a2_lidar.log" ros2 run ch14_adv_ops tf_probe \
  --target map --source lidar_link --px 2.3 --py 0
run_for 10 "$RUN/a2_pan.log" ros2 run ch14_adv_ops tf_probe \
  --target map --source pan_link --px 0 --py 0
run_for 5 "$RUN/a2_echo.log" ros2 run tf2_ros tf2_echo map lidar_link
stop_bg "$pub"
check "LAB-A2 lidar point" "$RUN/a2_lidar.log" "RESULT target=map source=lidar_link x=1.000 y=4.600"
check "LAB-A2 pan joint reflected" "$RUN/a2_pan.log" "source=pan_link x=1.000 y=2.100"
check "LAB-A2 pan yaw 120" "$RUN/a2_pan.log" "yaw_deg=120.00"
check "LAB-A2 tf2_echo" "$RUN/a2_echo.log" "Translation:"

# LAB-A3 외인 오차 주입/보정
for cond in nominal injected corrected; do
  case "$cond" in
    nominal)   args="--yaw-error-rad 0" ;;
    injected)  args="--yaw-error-rad 0.03" ;;
    corrected) args="--yaw-error-rad 0.03 --correction-rad -0.03" ;;
  esac
  pub=$(run_bg "$RUN/a3_${cond}_pub.log" ros2 run ch14_adv_calib extrinsic_broadcaster $args)
  sleep 2
  run_for 10 "$RUN/a3_${cond}.log" ros2 run ch14_adv_ops tf_probe \
    --target map --source lidar_link --px 10 --py 0
  stop_bg "$pub"
done
python3 - "$RUN" >> "$RUN/summary.txt" <<'PYEOF'
import math, pathlib, re, sys
run = pathlib.Path(sys.argv[1])
def point(name):
    m = re.search(r"RESULT .*x=(-?[0-9.]+) y=(-?[0-9.]+)",
                  (run / name).read_text(errors="replace"))
    return (float(m.group(1)), float(m.group(2))) if m else None
nominal = point("a3_nominal.log")
injected = point("a3_injected.log")
corrected = point("a3_corrected.log")
if nominal and injected and corrected:
    err_inj = math.hypot(injected[0]-nominal[0], injected[1]-nominal[1])
    err_cor = math.hypot(corrected[0]-nominal[0], corrected[1]-nominal[1])
    ok = abs(err_inj - 0.300) <= 0.03 and err_cor <= 0.02
    print(f"{'PASS' if ok else 'FAIL'} LAB-A3 extrinsic nominal={nominal} "
          f"injected={injected} injected_error_m={err_inj:.3f} "
          f"predicted_m=0.300 corrected={corrected} "
          f"corrected_error_m={err_cor:.3f}")
else:
    print(f"FAIL LAB-A3 extrinsic nominal={nominal} injected={injected} "
          f"corrected={corrected}")
PYEOF
grep -q "PASS LAB-A3" "$RUN/summary.txt" || failed=1

# LAB-A4 다중 로봇 분리 vs 이름 공유
pub=$(run_bg "$RUN/a4_sep_pub.log" ros2 launch ch14_adv_fleet fleet.launch.py mode:=separated)
sleep 2
run_for 10 "$RUN/a4_robot1.log" ros2 run ch14_adv_ops tf_probe \
  --target map --source robot1/lidar_link --px 0
run_for 10 "$RUN/a4_robot2.log" ros2 run ch14_adv_ops tf_probe \
  --target map --source robot2/lidar_link --px 0
stop_bg "$pub"
check "LAB-A4 robot1 independent" "$RUN/a4_robot1.log" "source=robot1/lidar_link x=0.300"
check "LAB-A4 robot2 independent" "$RUN/a4_robot2.log" "source=robot2/lidar_link x=5.300"
pub=$(run_bg "$RUN/a4_shared_pub.log" ros2 run ch14_adv_fleet fleet_broadcaster --mode shared)
sleep 2
run_for 15 "$RUN/a4_shared.log" ros2 run ch14_adv_ops tf_probe \
  --target map --source lidar_link --px 0 --samples 12 --interval 0.25
stop_bg "$pub"
python3 - "$RUN/a4_shared.log" >> "$RUN/summary.txt" <<'PYEOF'
import pathlib, re, sys
text = pathlib.Path(sys.argv[1]).read_text(errors="replace")
xs = sorted(set(re.findall(r"SAMPLE \d+ x=(-?[0-9.]+)", text)))
ok = "0.300" in xs and "5.300" in xs
print(f"{'PASS' if ok else 'FAIL'} LAB-A4 shared interference distinct_x={xs}")
PYEOF
grep -q "PASS LAB-A4 shared" "$RUN/summary.txt" || failed=1

# LAB-A5 스탬프 오프셋
pub=$(run_bg "$RUN/a5_pub.log" ros2 run ch14_adv_fleet rotating_broadcaster --omega 0.5)
sleep 1
run_for 15 "$RUN/a5_stamp_compare.log" ros2 run ch14_adv_fleet stamp_compare
stop_bg "$pub"
python3 - "$RUN/a5_stamp_compare.log" >> "$RUN/summary.txt" <<'PYEOF'
import pathlib, re, sys
text = pathlib.Path(sys.argv[1]).read_text(errors="replace")
m = re.search(r"DIFF_YAW=(-?[0-9.]+)", text)
diff = float(m.group(1)) if m else None
ok = diff is not None and abs(abs(diff) - 0.20) <= 0.06
print(f"{'PASS' if ok else 'FAIL'} LAB-A5 stamp diff_yaw={diff} expected=0.20")
PYEOF
grep -q "PASS LAB-A5 stamp" "$RUN/summary.txt" || failed=1
pub=$(run_bg "$RUN/a5_offset_pub.log" ros2 run ch14_adv_fleet rotating_broadcaster \
  --omega 0.5 --stamp-offset-sec -0.4)
sleep 2
run_for 10 "$RUN/a5_offset_probe.log" ros2 run ch14_adv_ops tf_probe \
  --target map --source lidar_link --stamp-mode now
stop_bg "$pub"
check "LAB-A5 offset extrapolation reproduced" "$RUN/a5_offset_probe.log" "LOOKUP_FAILED"

# LAB-A6 rosbag 기록/재생과 use_sim_time
pub=$(run_bg "$RUN/a6_pub.log" ros2 run ch14_adv_fleet rotating_broadcaster --omega 0.5)
sleep 2
rec=$(run_bg "$RUN/a6_record.log" ros2 bag record -o "$RUN/adv_bag" /tf /tf_static)
sleep 6
stop_bg "$rec"
stop_bg "$pub"
if [ -f "$RUN/adv_bag/metadata.yaml" ]; then
  note "PASS LAB-A6 bag recorded"
else
  note "FAIL LAB-A6 bag recorded (metadata.yaml missing)"; failed=1
fi
play=$(run_bg "$RUN/a6_play_sim.log" ros2 bag play "$RUN/adv_bag" --clock)
sleep 1
run_for 10 "$RUN/a6_probe_sim.log" ros2 run ch14_adv_ops tf_probe \
  --target map --source lidar_link --stamp-mode now \
  --ros-args -p use_sim_time:=true
stop_bg "$play"
check "LAB-A6 sim time lookup" "$RUN/a6_probe_sim.log" "RESULT target=map source=lidar_link"
play=$(run_bg "$RUN/a6_play_wall.log" ros2 bag play "$RUN/adv_bag" --clock)
sleep 1
run_for 10 "$RUN/a6_probe_wall.log" ros2 run ch14_adv_ops tf_probe \
  --target map --source lidar_link --stamp-mode now --timeout 3
stop_bg "$play"
check "LAB-A6 wall time mismatch reproduced" "$RUN/a6_probe_wall.log" "LOOKUP_FAILED"

# LAB-A7 Nav2 조건·운영 진단
pub=$(run_bg "$RUN/a7_pub.log" ros2 run ch14_adv_fleet rotating_broadcaster --rate-hz 10)
sleep 2
run_for 12 "$RUN/a7_health_ok.log" ros2 run ch14_adv_ops health_check --window 3
stop_bg "$pub"
check "LAB-A7 health pass" "$RUN/a7_health_ok.log" "verdict=PASS"
pub=$(run_bg "$RUN/a7_degraded_pub.log" ros2 run ch14_adv_fleet rotating_broadcaster --rate-hz 1)
sleep 2
run_for 12 "$RUN/a7_health_degraded.log" ros2 run ch14_adv_ops health_check --window 3
stop_bg "$pub"
check "LAB-A7 degraded rate detected" "$RUN/a7_health_degraded.log" "verdict=FAIL reasons=rate"

# LAB-A8 재시도·폴백 패턴
res=$(run_bg "$RUN/a8_resilient.log" ros2 run ch14_adv_ops resilient_lookup \
  --target map --source lidar_link --max-attempts 8)
sleep 2
pub=$(run_bg "$RUN/a8_pub.log" ros2 run ch14_adv_fleet rotating_broadcaster --omega 0.5)
sleep 6
stop_bg "$res"
check "LAB-A8 retry logged" "$RUN/a8_resilient.log" "RETRY attempt="
check "LAB-A8 survives delayed broadcaster" "$RUN/a8_resilient.log" "RESULT target=map source=lidar_link"
run_for 20 "$RUN/a8_fallback.log" ros2 run ch14_adv_ops resilient_lookup \
  --target map --source no_such_frame --fallback-source base_link --max-attempts 3
stop_bg "$pub"
check "LAB-A8 fallback used" "$RUN/a8_fallback.log" "FALLBACK_USED source=base_link"
check "LAB-A8 fallback result" "$RUN/a8_fallback.log" "RESULT target=map source=base_link"


echo "===== summary ====="; cat "$RUN/summary.txt"
python3 - "$RUN" <<'PYEOF'
import pathlib, sys
run = pathlib.Path(sys.argv[1])
text = (run / "summary.txt").read_text()
for name in ("check.log", "build.log"):
    p = run / name
    if p.exists():
        text += f"\n--- {name} tail ---\n" + p.read_text(errors="replace")[-3000:]
for p in sorted(run.glob("*.log")):
    if p.name in ("check.log", "build.log"):
        continue
    text += f"\n--- {p.name} ---\n" + p.read_text(errors="replace")[:500]
enc = text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
print(f"::notice title=CH14 CPP summary::{enc}")
PYEOF
if (( failed )); then note "CI HOLD: $RUN"; exit 1; fi
note "CI PASS: $RUN"
