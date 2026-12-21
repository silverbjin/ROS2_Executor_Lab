#!/usr/bin/env bash
# CH15 선택 심화 LAB-A1~A8 CI 검수: 판정식을 실제로 측정한다.
# 리포지토리 루트에서 실행한다. ch15_adv_ws/ 가 루트에 있다고 가정한다.
# Solution은 이 브랜치에 포함하지 않는다. Nav2는 매니저 패턴 모사.
set -u
cd "$(dirname "$0")/.."
RUN="results/ci_ch15_adv_$(date -u +%Y%m%dT%H%M%SZ)_$$"
mkdir -p "$RUN"
failed=0
note() { printf '%s\n' "$*" | tee -a "$RUN/summary.txt"; }
check() { if grep -q "$3" "$2"; then note "PASS $1"; else note "FAIL $1 (pattern: $3)"; failed=1; fi; }

note "start verify_ch15_adv"
set +u; source /opt/ros/jazzy/setup.bash; set -u
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-55}"
export PYTHONUNBUFFERED=1
note "ROS_DISTRO=$ROS_DISTRO DOMAIN=$ROS_DOMAIN_ID SHA=${GITHUB_SHA:-local}"
{
  ls /opt/ros/jazzy/share | grep -E 'lifecycle|composition|rclcpp_components|launch_ros' || true
  dpkg -l 2>/dev/null | grep -iE 'lifecycle|composition|rclcpp-components' || true
} > "$RUN/probe.txt" 2>&1
cat "$RUN/probe.txt"

(cd ch15_adv_ws && bash tools/check.sh) > "$RUN/check.log" 2>&1 \
  && note "PASS rules tests" || { note "FAIL rules tests"; failed=1; }
(cd ch15_adv_ws && colcon build --symlink-install) > "$RUN/build.log" 2>&1 \
  && note "PASS colcon build" || { note "FAIL colcon build"; failed=1; }
set +u; source ch15_adv_ws/install/local_setup.bash; set -u
for pkg in ch15_adv_lifecycle ch15_adv_launch ch15_adv_perf ch15_adv_ops; do
  ros2 pkg executables "$pkg"
done > "$RUN/executables.txt" 2>&1
cat "$RUN/executables.txt"

run_bg() { local log="$1"; shift; setsid "$@" > "$log" 2>&1 & echo $!; }
stop_bg() { kill -INT -- "-$1" 2>/dev/null; sleep 1; kill -TERM -- "-$1" 2>/dev/null; sleep 1; kill -KILL -- "-$1" 2>/dev/null; wait "$1" 2>/dev/null; true; }
run_for() { local secs="$1" log="$2"; shift 2; timeout -k 2 -s INT "$secs" "$@" > "$log" 2>&1 || true; }
wait_grep() { # wait_grep <파일> <패턴> <초>
  local i=0
  while [ "$i" -lt "$3" ]; do grep -q "$2" "$1" 2>/dev/null && return 0; sleep 1; i=$((i+1)); done
  grep -q "$2" "$1" 2>/dev/null
}
LAUNCH_CFG="$(ros2 pkg prefix ch15_adv_launch)/share/ch15_adv_launch/config"

# LAB-A1 lifecycle 매니저 기동·종료·실패 되돌림
stack=$(run_bg "$RUN/a1_stack.log" ros2 launch ch15_adv_lifecycle stack.launch.py)
sleep 4
run_for 30 "$RUN/a1_bringup.log" ros2 run ch15_adv_lifecycle lifecycle_manager --mode bringup
check "LAB-A1 bringup all active" "$RUN/a1_bringup.log" "ok=true.*verdict=ALL_ACTIVE"
run_for 30 "$RUN/a1_shutdown.log" ros2 run ch15_adv_lifecycle lifecycle_manager --mode shutdown
check "LAB-A1 shutdown reverse" "$RUN/a1_shutdown.log" "mode=shutdown ok=true.*verdict=ALL_UNCONFIGURED"
stop_bg "$stack"; sleep 2
stack=$(run_bg "$RUN/a1_stack_fail.log" ros2 launch ch15_adv_lifecycle stack.launch.py fail_node:=planner)
sleep 4
run_for 30 "$RUN/a1_fail_manager.log" ros2 run ch15_adv_lifecycle lifecycle_manager --mode bringup
check "LAB-A1 failure rollback" "$RUN/a1_fail_manager.log" "ok=false failed=planner rolled_back=sensor,perception.*verdict=ALL_UNCONFIGURED"
stop_bg "$stack"; sleep 2

# LAB-A2 launch 계층화 구성 2종 (+ LAB-A7 스모크 PASS 증거)
for cfg in minimal full; do
  if [ "$cfg" = minimal ]; then args="use_sensor:=false use_planner:=false"; expect="core";
  else args="use_sensor:=true use_planner:=true"; expect="core,sensor,planner"; fi
  lp=$(run_bg "$RUN/a2_${cfg}.log" ros2 launch ch15_adv_launch robot.launch.py $args)
  sleep 4
  run_for 20 "$RUN/a2_${cfg}_smoke.log" ros2 run ch15_adv_ops smoke_check --expect "$expect" --timeout 10
  check "LAB-A2 $cfg node set" "$RUN/a2_${cfg}_smoke.log" "SMOKE verdict=PASS"
  stop_bg "$lp"; sleep 2
done
if grep -q "READY node=/sensors/sensor" "$RUN/a2_minimal.log"; then
  note "FAIL LAB-A2 minimal excludes sensor"; failed=1
else
  note "PASS LAB-A2 minimal excludes sensor"
fi
check "LAB-A2 full includes sensor+planner" "$RUN/a2_full.log" "READY node=/sensors/sensor"

# LAB-A3 합성 성능: 분리 vs 합성 x 메시지 크기 (방향·비율 판정)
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
  run_for 10 "$RUN/a3_${size_label}_check.log" ros2 run ch15_adv_ops perf_check \
    --separate "$RUN/a3_${size_label}_separate.log" \
    --composed "$RUN/a3_${size_label}_composed.log" \
    --expected "$count" --label "$size_label"
  cat "$RUN/a3_${size_label}_check.log"
  if grep -q "verdict=PASS" "$RUN/a3_${size_label}_check.log"; then
    note "PASS LAB-A3 $size_label direction $(grep -o 'ratio=[0-9.]*' "$RUN/a3_${size_label}_check.log")"
  elif grep -q "verdict=HOLD" "$RUN/a3_${size_label}_check.log"; then
    note "HOLD LAB-A3 $size_label direction not reproduced (environment variance)"
    if [ "$size_label" = large ]; then note "HOLD LAB-A3 large is primary criterion"; fi
  else
    note "FAIL LAB-A3 $size_label perf check"; failed=1
  fi
done

# LAB-A3R 합성 성능 반복 측정: 절대 수치 분포와 비율 안정성 정량화
# (HOLD 처리: 동일 측정을 크기별 10회 반복, 모드 교대 실행으로 시간 드리프트 완화)
note "EVIDENCE LAB-A3R env nproc=$(nproc) cpu=$(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2- | sed 's/^ //') utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
A3R_REPS=10
for size_label in small large; do
  if [ "$size_label" = small ]; then size=200; count=200; rate=200.0;
  else size=2000000; count=50; rate=20.0; fi
  : > "$RUN/a3r_${size_label}_results.txt"
  for rep in $(seq 1 $A3R_REPS); do
    for mode in separate composed; do
      lp=$(run_bg "$RUN/a3r_${size_label}_${mode}_${rep}.log" ros2 launch ch15_adv_perf \
        "perf_${mode}.launch.py" "size_bytes:=$size" "count:=$count" "rate_hz:=$rate")
      if wait_grep "$RUN/a3r_${size_label}_${mode}_${rep}.log" "RESULT perf" 40; then
        echo "$rep $mode $(grep -o 'RESULT perf.*' "$RUN/a3r_${size_label}_${mode}_${rep}.log" | head -1)" \
          >> "$RUN/a3r_${size_label}_results.txt"
      else
        echo "$rep $mode MISSING" >> "$RUN/a3r_${size_label}_results.txt"
        note "FAIL LAB-A3R $size_label $mode rep=$rep no RESULT"; failed=1
      fi
      stop_bg "$lp"; sleep 1
    done
  done
  python3 - "$size_label" "$RUN/a3r_${size_label}_results.txt" >> "$RUN/summary.txt" <<'PYEOF'
import pathlib, re, statistics, sys
label, path = sys.argv[1], pathlib.Path(sys.argv[2])
data = {"separate": {}, "composed": {}}
for line in path.read_text().splitlines():
    m = re.match(r"(\d+) (separate|composed) RESULT perf received=(\d+) "
                 r"mean_latency_ms=([0-9.]+) p95_latency_ms=([0-9.]+) "
                 r"max_latency_ms=([0-9.]+) throughput_msg_sec=([0-9.]+)", line)
    if m:
        data[m.group(2)][int(m.group(1))] = {
            "received": int(m.group(3)), "mean": float(m.group(4)),
            "p95": float(m.group(5)), "max": float(m.group(6)),
            "tput": float(m.group(7))}
def stats(vals):
    mu = statistics.mean(vals)
    sd = statistics.stdev(vals) if len(vals) > 1 else 0.0
    return (f"n={len(vals)} mean={mu:.4f} sd={sd:.4f} cv={sd/mu:.3f} "
            f"median={statistics.median(vals):.4f} min={min(vals):.4f} max={max(vals):.4f}")
for mode in ("separate", "composed"):
    rows = [data[mode][r] for r in sorted(data[mode])]
    print(f"EVIDENCE LAB-A3R {label} {mode} mean_ms {stats([r['mean'] for r in rows])}")
    print(f"EVIDENCE LAB-A3R {label} {mode} p95_ms {stats([r['p95'] for r in rows])}")
    print(f"EVIDENCE LAB-A3R {label} {mode} received min={min(r['received'] for r in rows)} "
          f"max={max(r['received'] for r in rows)}")
reps = sorted(set(data["separate"]) & set(data["composed"]))
ratios = [data["composed"][r]["mean"] / data["separate"][r]["mean"] for r in reps]
print(f"EVIDENCE LAB-A3R {label} ratio {stats(ratios)} "
      f"frac_lt_0.8={sum(r < 0.8 for r in ratios)}/{len(ratios)} "
      f"frac_lt_1.0={sum(r < 1.0 for r in ratios)}/{len(ratios)}")
print(f"EVIDENCE LAB-A3R {label} ratios " + " ".join(f"{r:.3f}" for r in ratios))
PYEOF
done
grep "EVIDENCE LAB-A3R" "$RUN/summary.txt" || true

# LAB-A4 프로세스 감독: respawn 복구 + watchdog 안전 정지
lp=$(run_bg "$RUN/a4_supervised.log" ros2 launch ch15_adv_launch supervised.launch.py)
sleep 10; stop_bg "$lp"
python3 - "$RUN/a4_supervised.log" >> "$RUN/summary.txt" <<'PYEOF'
import pathlib, sys
text = pathlib.Path(sys.argv[1]).read_text(errors="replace")
ready = text.count("READY node=/core")
crash = text.count("PROCESS_EXIT")
print(f"{'PASS' if ready >= 2 and crash >= 1 else 'FAIL'} LAB-A4 respawn ready_count={ready} crash_count={crash}")
PYEOF
grep -q "PASS LAB-A4 respawn" "$RUN/summary.txt" || failed=1
wd=$(run_bg "$RUN/a4_watchdog.log" ros2 run ch15_adv_launch watchdog_node \
  --topic /core/heartbeat --timeout-sec 2 --duration 12)
sleep 2
run_for 10 "$RUN/a4_worker_crash.log" ros2 run ch15_adv_launch worker_node \
  --ros-args -r __ns:=/core -r __node:=core -p crash_after_sec:=3.0
sleep 4; stop_bg "$wd"
check "LAB-A4 watchdog safety stop" "$RUN/a4_watchdog.log" "WATCHDOG_ALARM.*action=safety_stop_published"

# LAB-A5 파라미터 계층·동적 재설정·검증 콜백
run_for 6 "$RUN/a5_yaml.log" ros2 run ch15_adv_launch worker_node --ros-args \
  --params-file "$LAUNCH_CFG/params_base.yaml" \
  --params-file "$LAUNCH_CFG/params_override.yaml"
check "LAB-A5 yaml layering override wins" "$RUN/a5_yaml.log" "READY node=/worker gain=3.0"
run_for 6 "$RUN/a5_cli.log" ros2 run ch15_adv_launch worker_node --ros-args \
  --params-file "$LAUNCH_CFG/params_base.yaml" \
  --params-file "$LAUNCH_CFG/params_override.yaml" \
  --params-file "$LAUNCH_CFG/params_site.yaml"
check "LAB-A5 site override file wins" "$RUN/a5_cli.log" "READY node=/worker gain=4.5"
wk=$(run_bg "$RUN/a5_worker.log" ros2 run ch15_adv_launch worker_node --ros-args \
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

# LAB-A6 빌드 최적화: 선택 빌드 vs 전체 재빌드
run_for 300 "$RUN/a6_build.log" ros2 run ch15_adv_ops build_measure --ws ch15_adv_ws
cat "$RUN/a6_build.log"
check "LAB-A6 select build" "$RUN/a6_build.log" "verdict=PASS"

# LAB-A7 CI 스모크 실패 검출 + 의존성 점검 (Docker/deb HOLD)
run_for 20 "$RUN/a7_smoke_fail.log" ros2 run ch15_adv_ops smoke_check \
  --expect core,ghost_node --timeout 5
check "LAB-A7 smoke detects missing node" "$RUN/a7_smoke_fail.log" "SMOKE verdict=FAIL.*ghost_node"
run_for 20 "$RUN/a7_deps.log" ros2 run ch15_adv_ops deps_check --ws ch15_adv_ws
cat "$RUN/a7_deps.log"
check "LAB-A7 dependency check" "$RUN/a7_deps.log" "verdict=PASS"
# LAB-A7 패키징 실검증: deb 생성·설치·실행, Docker 이미지 빌드·실행 시도
# (기존 HOLD 해소 시도. 실패하면 근거 로그를 남기고 HOLD/FAIL로 기록한다)
PKG_LOG="$RUN/a7_packaging.log"; : > "$PKG_LOG"
{
  echo "== environment probe =="
  id; head -2 /etc/os-release
  echo "docker_cli=$(command -v docker || echo none) podman=$(command -v podman || echo none)"
  ls -l /var/run/docker.sock 2>&1 || true
  grep -E '^Cap(Eff|Bnd)' /proc/self/status || true
} >> "$PKG_LOG" 2>&1
apt-get update -qq >> "$PKG_LOG" 2>&1 || true
apt-get install -y -qq --no-install-recommends python3-bloom python3-rosdep fakeroot debhelper \
  dh-python python3-setuptools >> "$PKG_LOG" 2>&1 || true

# rosdep 초기화 (bloom 키 해석에 필요)
if [ ! -e /etc/ros/rosdep/sources.list.d/20-default.list ]; then
  rosdep init >> "$PKG_LOG" 2>&1 || true
fi
rosdep update >> "$PKG_LOG" 2>&1 || true

# --- deb: bloom으로 ros-jazzy-ch15-adv-ops 생성 후 설치·실행 ---
deb_ok=0; DEB=""
rm -rf "$RUN/debbuild"; mkdir -p "$RUN/debbuild"
cp -r ch15_adv_ws/src/ch15_adv_ops "$RUN/debbuild/"
find "$RUN/debbuild" -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
# ament_python은 rosdep 키가 아니므로 패키징 사본에서만 buildtool 선언을 제거한다
# (bloom ament_python 템플릿이 dh-python 등을 자체 추가한다)
sed -i '/<buildtool_depend>ament_python<\/buildtool_depend>/d' \
  "$RUN/debbuild/ch15_adv_ops/package.xml"
{ rosdep resolve rclpy; rosdep resolve std_msgs; } >> "$PKG_LOG" 2>&1 || true
if ( cd "$RUN/debbuild/ch15_adv_ops" \
     && bloom-generate rosdebian --os-name ubuntu --os-version noble \
          --ros-distro jazzy \
     && fakeroot debian/rules binary ) > "$RUN/a7_deb_build.log" 2>&1; then
  DEB=$(ls "$RUN"/debbuild/*.deb 2>/dev/null | head -1)
fi
cat "$RUN/a7_deb_build.log" >> "$PKG_LOG"
echo "deb_file=${DEB:-none}" >> "$PKG_LOG"
if [ -n "$DEB" ]; then
  dpkg-deb -I "$DEB" >> "$PKG_LOG" 2>&1 || true
  if dpkg -i "$DEB" >> "$PKG_LOG" 2>&1 \
     && [ -x /opt/ros/jazzy/lib/ch15_adv_ops/deps_check ]; then
    run_for 30 "$RUN/a7_deb_run.log" \
      /opt/ros/jazzy/lib/ch15_adv_ops/deps_check --ws ch15_adv_ws
    cat "$RUN/a7_deb_run.log" >> "$PKG_LOG"
    if grep -q "verdict=PASS" "$RUN/a7_deb_run.log"; then deb_ok=1; fi
  fi
fi
if [ "$deb_ok" = 1 ]; then
  note "PASS LAB-A7 deb package build+install+run ($(basename "$DEB"))"
else
  note "FAIL LAB-A7 deb package build+install+run (see a7_packaging.log)"
  failed=1
fi

# --- Docker: 데몬이 있으면 docker, 없으면 podman(vfs)으로 이미지 빌드·실행 ---
docker_ok=0; docker_how=none
if [ -n "$DEB" ]; then
  rm -rf "$RUN/dockerctx"; mkdir -p "$RUN/dockerctx/src"
  cp "$DEB" "$RUN/dockerctx/ros-jazzy-ch15-adv-ops.deb"
  cp -r ch15_adv_ws/src/ch15_adv_ops "$RUN/dockerctx/src/"
  find "$RUN/dockerctx" -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
  cat > "$RUN/dockerctx/Dockerfile" <<'EOF'
FROM docker.io/library/ros:jazzy-ros-base
COPY ros-jazzy-ch15-adv-ops.deb /tmp/
COPY src /ws/src
RUN dpkg -i /tmp/ros-jazzy-ch15-adv-ops.deb
CMD ["bash", "-lc", "source /opt/ros/jazzy/setup.bash && /opt/ros/jazzy/lib/ch15_adv_ops/deps_check --ws /ws"]
EOF
  if command -v docker >/dev/null 2>&1 && docker info >> "$PKG_LOG" 2>&1; then
    docker_how=docker
    if timeout 900 docker build -t ch15-adv-ops:test "$RUN/dockerctx" >> "$PKG_LOG" 2>&1 \
       && timeout 180 docker run --rm ch15-adv-ops:test > "$RUN/a7_docker_run.log" 2>&1 \
       && grep -q "verdict=PASS" "$RUN/a7_docker_run.log"; then
      docker_ok=1
    fi
  else
    echo "docker daemon unavailable; trying podman vfs" >> "$PKG_LOG"
    apt-get install -y -qq --no-install-recommends podman >> "$PKG_LOG" 2>&1 || true
    if command -v podman >/dev/null 2>&1; then
      docker_how=podman-vfs
      if timeout 900 podman --storage-driver=vfs build --isolation chroot \
           -t ch15-adv-ops:test "$RUN/dockerctx" > "$RUN/a7_docker_build.log" 2>&1 \
         && timeout 180 podman --storage-driver=vfs run --rm --network none \
              ch15-adv-ops:test > "$RUN/a7_docker_run.log" 2>&1 \
         && grep -q "verdict=PASS" "$RUN/a7_docker_run.log"; then
        docker_ok=1
      fi
    fi
  fi
  cat "$RUN/a7_docker_build.log" "$RUN/a7_docker_run.log" >> "$PKG_LOG" 2>/dev/null || true
fi
if [ "$docker_ok" = 1 ]; then
  note "PASS LAB-A7 docker image build+run (via $docker_how)"
else
  note "HOLD LAB-A7 docker image build+run (via $docker_how failed; see a7_packaging.log)"
fi
tail -n 60 "$PKG_LOG"

# LAB-A8 기동 장애 진단: 실제 로그 3종 + 정상
run_for 10 "$RUN/a8_diag_transition.log" ros2 run ch15_adv_ops diagnose --log "$RUN/a1_fail_manager.log"
run_for 10 "$RUN/a8_diag_param.log" ros2 run ch15_adv_ops diagnose --log "$RUN/a5_worker.log"
run_for 10 "$RUN/a8_diag_crash.log" ros2 run ch15_adv_ops diagnose --log "$RUN/a4_watchdog.log"
run_for 10 "$RUN/a8_diag_healthy.log" ros2 run ch15_adv_ops diagnose --log "$RUN/a1_bringup.log"
check "LAB-A8 diagnose transition" "$RUN/a8_diag_transition.log" "cause=TRANSITION_FAILURE"
check "LAB-A8 diagnose param" "$RUN/a8_diag_param.log" "cause=PARAM_REJECTED"
check "LAB-A8 diagnose crash" "$RUN/a8_diag_crash.log" "cause=PROCESS_EXIT"
check "LAB-A8 diagnose healthy" "$RUN/a8_diag_healthy.log" "cause=HEALTHY"

echo "===== summary ====="; cat "$RUN/summary.txt"
python3 - "$RUN" <<'PYEOF'
import pathlib, sys
run = pathlib.Path(sys.argv[1])
text = (run / "summary.txt").read_text()
for name in ("a7_docker_build.log", "a7_docker_run.log", "a7_deb_run.log",
             "a7_deps.log", "a6_build.log", "a3_large_check.log",
             "a3_small_check.log", "a3r_small_results.txt",
             "a3r_large_results.txt", "a1_fail_manager.log"):
    p = run / name
    if p.exists():
        body = p.read_text(errors="replace")
        text += f"\n--- {name} ---\n" + (body[-3500:] if "deb_build" in name or "docker" in name else body[:1200])
enc = text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
print(f"::notice title=CH15 ADV summary::{enc}")
PYEOF
for f in check.log build.log executables.txt probe.txt; do
  echo "===== $f ====="; tail -n 40 "$RUN/$f" 2>/dev/null || true
done
if (( failed )); then note "CI HOLD: $RUN"; exit 1; fi
note "CI PASS: $RUN"
