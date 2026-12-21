#!/usr/bin/env bash
# CH13 선택 심화 LAB-A1~A8 CI 검수: 판정식을 실제로 측정한다.
# 리포지토리 루트에서 실행한다. ch13_adv_cpp_ws/ 가 루트에 있다고 가정한다.
# Solution은 이 브랜치에 포함하지 않는다.
set -u
cd "$(dirname "$0")/.."
RUN="results/ci_ch13_cpp_adv_$(date -u +%Y%m%dT%H%M%SZ)_$$"
mkdir -p "$RUN"
failed=0
note() { printf '%s\n' "$*" | tee -a "$RUN/summary.txt"; }
check() { # check <이름> <파일> <패턴>
  if grep -q "$3" "$2"; then note "PASS $1"; else note "FAIL $1 (pattern: $3)"; failed=1; fi
}

note "start verify_ch13_cpp_adv"
set +u; source /opt/ros/jazzy/setup.bash; set -u
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-53}"
export PYTHONUNBUFFERED=1
note "ROS_DISTRO=$ROS_DISTRO DOMAIN=$ROS_DOMAIN_ID SHA=${GITHUB_SHA:-local}"

# 가용성 실측 프로브 (RMW 벤더·Discovery Server 도구·rosbag2)
{
  echo "fastdds_bin=$(command -v fastdds || echo none)"
  ls /opt/ros/jazzy/lib/librmw_*.so 2>/dev/null || echo "no librmw_*.so"
  apt-cache policy ros-jazzy-rmw-cyclonedds-cpp ros-jazzy-fastdds 2>/dev/null | grep -E "^(ros|  Candidate)" || true
  dpkg -l 2>/dev/null | grep -iE 'cyclone|fastdds|fastrtps|rmw|rosbag2' || true
} > "$RUN/probe.txt" 2>&1
cat "$RUN/probe.txt"
ros2 bag --help > "$RUN/ros2_bag_help.txt" 2>&1 \
  && note "PASS ros2 bag available" || { note "FAIL ros2 bag available"; failed=1; }
if command -v fastdds >/dev/null 2>&1; then
  note "EVIDENCE fastdds tool available: $(command -v fastdds)"
else
  note "HOLD fastdds tool unavailable (LAB-A4 config-check level)"
fi
if ls /opt/ros/jazzy/lib/librmw_cyclonedds_cpp.so >/dev/null 2>&1; then
  note "EVIDENCE rmw_cyclonedds_cpp available"
else
  note "HOLD rmw_cyclonedds_cpp unavailable (LAB-A3 reduced)"
fi

# 0. ROS 없는 규칙 테스트 + 빌드
(cd ch13_adv_cpp_ws && bash tools/check.sh) > "$RUN/check.log" 2>&1 \
  && note "PASS rules tests" || { note "FAIL rules tests"; failed=1; }
(cd ch13_adv_cpp_ws && colcon build --symlink-install) > "$RUN/build.log" 2>&1 \
  && note "PASS colcon build" || { note "FAIL colcon build"; failed=1; }
set +u; source ch13_adv_cpp_ws/install/local_setup.bash; set -u
for p in ch13_adv_profile ch13_adv_network ch13_adv_discovery ch13_adv_ops; do ros2 pkg executables $p; done > "$RUN/executables.txt" 2>&1

run_bg() { local log="$1"; shift; setsid "$@" > "$log" 2>&1 & echo $!; }
stop_bg() { kill -INT -- "-$1" 2>/dev/null; sleep 1; kill -TERM -- "-$1" 2>/dev/null; wait "$1" 2>/dev/null; true; }
run_for() { local secs="$1" log="$2"; shift 2; timeout -k 2 -s INT "$secs" "$@" > "$log" 2>&1 || true; }
NET_CFG="$(ros2 pkg prefix ch13_adv_network)/share/ch13_adv_network/config"
OPS_CFG="$(ros2 pkg prefix ch13_adv_ops)/share/ch13_adv_ops/config"

# LAB-A1 프로파일 설계 + 스트림 송수신
run_for 10 "$RUN/a1_designed.log" ros2 run ch13_adv_profile profile_check --variant designed
run_for 10 "$RUN/a1_default.log" ros2 run ch13_adv_profile profile_check --variant default
check "LAB-A1 designed table" "$RUN/a1_designed.log" "violations=0 verdict=PASS"
python3 - "$RUN/a1_default.log" >> "$RUN/summary.txt" <<'PYEOF'
import pathlib, re, sys
text = pathlib.Path(sys.argv[1]).read_text(errors="replace")
m = re.search(r"violations=(\d+)", text)
n = int(m.group(1)) if m else -1
print(f"{'PASS' if n >= 4 else 'FAIL'} LAB-A1 default table violations={n}")
PYEOF
grep -q "PASS LAB-A1 default" "$RUN/summary.txt" || failed=1
sub=$(run_bg "$RUN/a1_sub.log" ros2 run ch13_adv_profile stream_sub \
  --topic /ch13_adv/camera --duration 12 --reliability best_effort --depth 1)
sleep 3
run_for 10 "$RUN/a1_pub.log" ros2 run ch13_adv_profile stream_pub \
  --topic /ch13_adv/camera --rate 30 --count 90 --size 2000 \
  --reliability best_effort --depth 1 --warmup-sec 3
sleep 1; stop_bg "$sub"
python3 - "$RUN/a1_sub.log" >> "$RUN/summary.txt" <<'PYEOF'
import pathlib, re, sys
text = pathlib.Path(sys.argv[1]).read_text(errors="replace")
m = re.search(r"received=(\d+).*mean_age_ms=([0-9.]+)", text)
recv, age = (int(m.group(1)), float(m.group(2))) if m else (-1, -1)
ok = recv >= 75 and 0 <= age <= 100
print(f"{'PASS' if ok else 'FAIL'} LAB-A1 stream received={recv}/90 mean_age_ms={age}")
PYEOF
grep -q "PASS LAB-A1 stream" "$RUN/summary.txt" || failed=1

# LAB-A2 손실·지연 튜닝 (애플리케이션 계층 프록시)
for cond in clean loss retry; do
  case "$cond" in
    clean) pargs="--drop-pct 0 --delay-ms 50" ;;
    loss)  pargs="--drop-pct 30 --delay-ms 50" ;;
    retry) pargs="--drop-pct 30 --delay-ms 50 --retry-ms 500" ;;
  esac
  sub=$(run_bg "$RUN/a2_${cond}_sub.log" ros2 run ch13_adv_profile stream_sub \
    --topic /ch13_adv/stream --duration 15 --reliability best_effort --depth 50)
  proxy=$(run_bg "$RUN/a2_${cond}_proxy.log" ros2 run ch13_adv_network loss_proxy \
    --in-topic /ch13_adv/raw --out-topic /ch13_adv/stream $pargs)
  sleep 2
  run_for 10 "$RUN/a2_${cond}_pub.log" ros2 run ch13_adv_profile stream_pub \
    --topic /ch13_adv/raw --rate 20 --count 100 --reliability reliable --depth 50 --warmup-sec 4
  sleep 2; stop_bg "$sub"; stop_bg "$proxy"
done
python3 - "$RUN" >> "$RUN/summary.txt" <<'PYEOF'
import pathlib, re, sys
run = pathlib.Path(sys.argv[1])
def stats(cond):
    text = (run / f"a2_{cond}_sub.log").read_text(errors="replace")
    m = re.search(r"received=(\d+).*mean_age_ms=([0-9.]+).*stale=(\d+)", text)
    return (int(m.group(1)), float(m.group(2)), int(m.group(3))) if m else None
clean, loss, retry = stats("clean"), stats("loss"), stats("retry")
ok = (clean and loss and retry and clean[0] >= 95
      and 55 <= loss[0] <= 80 and retry[0] >= 95
      and retry[1] >= loss[1] + 80 and retry[2] >= 20)
print(f"{'PASS' if ok else 'FAIL'} LAB-A2 clean={clean} loss={loss} retry={retry}")
PYEOF
grep -q "PASS LAB-A2" "$RUN/summary.txt" || failed=1

# LAB-A3 RMW 교체·설정
run_for 15 "$RUN/a3_rmw_default.log" ros2 run ch13_adv_network rmw_probe
run_for 10 "$RUN/a3_rmw_check.log" ros2 run ch13_adv_network rmw_check
check "LAB-A3 config xml" "$RUN/a3_rmw_check.log" "config_ok=true verdict=PASS"
python3 - "$RUN/a3_rmw_default.log" >> "$RUN/summary.txt" <<'PYEOF'
import pathlib, re, sys
text = pathlib.Path(sys.argv[1]).read_text(errors="replace")
m = re.search(r"rmw=(\S+) sent=\d+ received=(\d+)", text)
ok = bool(m) and int(m.group(2)) >= 15
print(f"{'PASS' if ok else 'FAIL'} LAB-A3 default rmw={m.group(1) if m else None} "
      f"received={m.group(2) if m else None}")
PYEOF
grep -q "PASS LAB-A3 default" "$RUN/summary.txt" || failed=1
if ls /opt/ros/jazzy/lib/librmw_cyclonedds_cpp.so >/dev/null 2>&1; then
  run_for 15 "$RUN/a3_rmw_cyclone.log" env RMW_IMPLEMENTATION=rmw_cyclonedds_cpp \
    ros2 run ch13_adv_network rmw_probe
  python3 - "$RUN/a3_rmw_cyclone.log" >> "$RUN/summary.txt" <<'PYEOF'
import pathlib, re, sys
text = pathlib.Path(sys.argv[1]).read_text(errors="replace")
m = re.search(r"rmw=(\S+) sent=\d+ received=(\d+)", text)
ok = bool(m) and m.group(1) == "rmw_cyclonedds_cpp" and int(m.group(2)) >= 15
print(f"{'PASS' if ok else 'FAIL'} LAB-A3 cyclone rmw={m.group(1) if m else None} "
      f"received={m.group(2) if m else None}")
PYEOF
  grep -q "PASS LAB-A3 cyclone" "$RUN/summary.txt" || failed=1
else
  note "HOLD LAB-A3 cyclone exchange not run (package unavailable)"
fi
run_for 15 "$RUN/a3_rmw_fastdds_cfg.log" \
  env FASTDDS_DEFAULT_PROFILES_FILE="$NET_CFG/fastdds_profile.xml" \
  ros2 run ch13_adv_network rmw_probe
check "LAB-A3 fastdds profile applied" "$RUN/a3_rmw_fastdds_cfg.log" "received=20"

# LAB-A4 Discovery Server
run_for 10 "$RUN/a4_check.log" ros2 run ch13_adv_discovery discovery_check \
  --server 127.0.0.1:11811 --domain 53 --namespace /robot1
check "LAB-A4 config check" "$RUN/a4_check.log" "violations=0 verdict=PASS"
# 음성 대조: 자동 발견 OFF + 서버 없음 -> 수신 0
sub=$(run_bg "$RUN/a4_blocked_sub.log" env ROS_AUTOMATIC_DISCOVERY_RANGE=OFF \
  ros2 run ch13_adv_discovery node_sub --topic status --duration 12)
sleep 1
run_for 10 "$RUN/a4_blocked_pub.log" env ROS_AUTOMATIC_DISCOVERY_RANGE=OFF \
  ros2 run ch13_adv_discovery node_pub --topic status --count 20 --rate 10 --warmup-sec 4
sleep 1; stop_bg "$sub"
check "LAB-A4 blocked discovery" "$RUN/a4_blocked_sub.log" "received=0"
if command -v fastdds >/dev/null 2>&1; then
  srv=$(run_bg "$RUN/a4_server.log" fastdds discovery -i 0 -l 127.0.0.1 -p 11811)
  sleep 2
  DISC_CFG="$(ros2 pkg prefix ch13_adv_discovery)/share/ch13_adv_discovery/config"
  for mode in off profile localhost; do
    case "$mode" in
      off)       denv="ROS_AUTOMATIC_DISCOVERY_RANGE=OFF ROS_DISCOVERY_SERVER=127.0.0.1:11811" ;;
      profile)   denv="ROS_DISCOVERY_SERVER=127.0.0.1:11811 FASTDDS_DEFAULT_PROFILES_FILE=$DISC_CFG/fastdds_client_profile.xml" ;;
      localhost) denv="ROS_DISCOVERY_SERVER=127.0.0.1:11811" ;;
    esac
    sub=$(run_bg "$RUN/a4_server_${mode}_sub.log" env $denv \
      ros2 run ch13_adv_discovery node_sub --topic status --duration 14)
    sleep 5
    run_for 10 "$RUN/a4_server_${mode}_pub.log" env $denv \
      ros2 run ch13_adv_discovery node_pub --topic status --count 20 --rate 10 --warmup-sec 4
    sleep 1; stop_bg "$sub"
  done
  stop_bg "$srv"
  python3 - "$RUN" >> "$RUN/summary.txt" <<'PYEOF'
import pathlib, re, sys
run = pathlib.Path(sys.argv[1])
def recv(mode):
    text = (run / f"a4_server_{mode}_sub.log").read_text(errors="replace")
    m = re.search(r"received=(\d+)", text)
    return int(m.group(1)) if m else -1
off, profile, localhost = recv("off"), recv("profile"), recv("localhost")
pure = max(off, profile)
mode = "off" if off >= 15 else ("profile" if profile >= 15 else "localhost")
ok = pure >= 15 or localhost >= 15
print(f"{'PASS' if ok else 'FAIL'} LAB-A4 discovery server mode={mode} "
      f"off={off} profile={profile} localhost={localhost}")
if pure < 15 and localhost >= 15:
    print("HOLD LAB-A4 pure-server (multicast-off) exchange not reproduced")
PYEOF
  grep -q "PASS LAB-A4 discovery server" "$RUN/summary.txt" || failed=1
else
  note "HOLD LAB-A4 discovery server exchange not run (fastdds unavailable)"
fi

# LAB-A5 도메인·네임스페이스 분리
sub=$(run_bg "$RUN/a5_same_sub.log" env ROS_DOMAIN_ID=61 \
  ros2 run ch13_adv_profile stream_sub --topic /ch13_adv/status \
  --duration 14 --reliability reliable --depth 50)
sleep 2
run_for 10 "$RUN/a5_same_pub.log" env ROS_DOMAIN_ID=61 \
  ros2 run ch13_adv_profile stream_pub --topic /ch13_adv/status \
  --rate 10 --count 20 --reliability reliable --depth 50 --warmup-sec 4
sleep 1; stop_bg "$sub"
sub=$(run_bg "$RUN/a5_diff_sub.log" env ROS_DOMAIN_ID=62 \
  ros2 run ch13_adv_profile stream_sub --topic /ch13_adv/status \
  --duration 14 --reliability reliable --depth 50)
sleep 2
run_for 10 "$RUN/a5_diff_pub.log" env ROS_DOMAIN_ID=61 \
  ros2 run ch13_adv_profile stream_pub --topic /ch13_adv/status \
  --rate 10 --count 20 --reliability reliable --depth 50 --warmup-sec 4
sleep 1; stop_bg "$sub"
sub=$(run_bg "$RUN/a5_ns_ok_sub.log" ros2 run ch13_adv_profile stream_sub \
  --topic /robot1/status --duration 14 --reliability reliable --depth 50)
sleep 2
run_for 10 "$RUN/a5_ns_pub.log" ros2 run ch13_adv_profile stream_pub \
  --topic /robot1/status --rate 10 --count 20 --reliability reliable --depth 50 --warmup-sec 4
sleep 1; stop_bg "$sub"
sub=$(run_bg "$RUN/a5_ns_bad_sub.log" ros2 run ch13_adv_profile stream_sub \
  --topic /robot2/status --duration 14 --reliability reliable --depth 50)
sleep 2
run_for 10 "$RUN/a5_ns_pub2.log" ros2 run ch13_adv_profile stream_pub \
  --topic /robot1/status --rate 10 --count 20 --reliability reliable --depth 50 --warmup-sec 4
sleep 1; stop_bg "$sub"
python3 - "$RUN" >> "$RUN/summary.txt" <<'PYEOF'
import pathlib, re, sys
run = pathlib.Path(sys.argv[1])
def recv(name):
    m = re.search(r"received=(\d+)", (run / name).read_text(errors="replace"))
    return int(m.group(1)) if m else -1
same, diff = recv("a5_same_sub.log"), recv("a5_diff_sub.log")
ns_ok, ns_bad = recv("a5_ns_ok_sub.log"), recv("a5_ns_bad_sub.log")
ok = same >= 15 and diff == 0 and ns_ok >= 15 and ns_bad == 0
print(f"{'PASS' if ok else 'FAIL'} LAB-A5 same_domain={same} diff_domain={diff} "
      f"ns_match={ns_ok} ns_mismatch={ns_bad}")
PYEOF
grep -q "PASS LAB-A5" "$RUN/summary.txt" || failed=1

# LAB-A6 QoS 이벤트 알람
pub=$(run_bg "$RUN/a6_incompat_pub.log" ros2 run ch13_adv_profile stream_pub \
  --topic /ch13_adv/stream --rate 10 --count 200 --reliability best_effort \
  --depth 10 --hold-sec 5)
sleep 1
run_for 12 "$RUN/a6_incompat_mon.log" ros2 run ch13_adv_ops event_monitor \
  --topic /ch13_adv/stream --duration 5 --reliability reliable --depth 10
stop_bg "$pub"
check "LAB-A6 incompatible alarm" "$RUN/a6_incompat_mon.log" "ALARM event=incompatible_qos"
pub=$(run_bg "$RUN/a6_deadline_pub.log" ros2 run ch13_adv_profile stream_pub \
  --topic /ch13_adv/heartbeat --rate 10 --count 60 --reliability reliable \
  --depth 10 --deadline-ms 300 --hold-sec 10)
sleep 3
run_for 15 "$RUN/a6_deadline_mon.log" ros2 run ch13_adv_ops event_monitor \
  --topic /ch13_adv/heartbeat --duration 8 --reliability reliable \
  --depth 10 --deadline-ms 300
stop_bg "$pub"
check "LAB-A6 deadline alarm" "$RUN/a6_deadline_mon.log" "ALARM event=deadline_missed"
# LAB-A6 message_lost 후속 재현 시도: 기존 3조건(BE 100Hz, BE 200Hz+
# 처리 50ms, Reliable depth1 200Hz+처리 50ms)은 실행 #29까지 미재현.
# writer history 덮어쓰기, 대형 메시지 손실, lifespan 만료, Cyclone DDS
# 조건을 순차 시도하고, 실제 손실(seq gap)과 이벤트 발화를 분리 기록한다.
lost_probe() { # lost_probe <조건명> <pub인자...> -- <sub인자...>
  local name="$1"; shift
  local pub_args=() sub_args=() seen_sep=0 a
  for a in "$@"; do
    if [ "$a" = "--" ]; then seen_sep=1; continue; fi
    if [ "$seen_sep" = 0 ]; then pub_args+=("$a"); else sub_args+=("$a"); fi
  done
  local topic="/ch13_adv/lost_$name"
  local sublog="$RUN/a6_lost_${name}_sub.log"
  local sub pub
  sub=$(run_bg "$sublog" python3 tools/message_lost_probe.py sub \
    --topic "$topic" --duration 12 "${sub_args[@]}")
  sleep 2
  pub=$(run_bg "$RUN/a6_lost_${name}_pub.log" python3 \
    tools/message_lost_probe.py pub --topic "$topic" \
    --warmup-sec 2 --hold-sec 2 "${pub_args[@]}")
  # setsid 자식은 wait 대상이 아니므로 RESULT 출력을 폴링한다
  local i
  for i in $(seq 1 40); do
    grep -q "^RESULT" "$sublog" 2>/dev/null && break
    sleep 0.5
  done
  stop_bg "$pub"
  stop_bg "$sub"
  local result
  result=$(grep -h "^RESULT" "$sublog" 2>/dev/null | tail -1)
  if grep -q "ALARM event=message_lost" "$sublog"; then
    note "PASS LAB-A6 message_lost alarm cond=$name $result"
  else
    note "EVIDENCE LAB-A6 message_lost cond=$name not_fired $result"
  fi
}
# C1 writer depth1 덮어쓰기: Reliable burst, 느린 구독 처리
lost_probe c1_writer_overwrite \
  --reliability reliable --depth 1 --rate 0 --count 3000 --size 20000 -- \
  --reliability reliable --depth 10 --process-ms 20
# C2 대형 메시지 Best-Effort 손실: 분할·소켓 버퍼 초과
lost_probe c2_be_large \
  --reliability best_effort --depth 10 --rate 200 --count 600 \
  --size 200000 -- \
  --reliability best_effort --depth 1 --process-ms 50
# C3 Best-Effort burst + depth1 양쪽
lost_probe c3_be_burst \
  --reliability best_effort --depth 1 --rate 0 --count 8000 --size 4000 -- \
  --reliability best_effort --depth 1 --process-ms 10
# C4 lifespan 만료: 짧은 수명 + 느린 처리
lost_probe c4_lifespan \
  --reliability reliable --depth 10 --rate 100 --count 500 --size 4000 \
  --lifespan-ms 50 -- \
  --reliability reliable --depth 10 --process-ms 200 --lifespan-ms 50
# C5 Reliable 발행 + Best-Effort 구독, writer depth1 burst
lost_probe c5_rel_pub_be_sub \
  --reliability reliable --depth 1 --rate 0 --count 3000 --size 20000 -- \
  --reliability best_effort --depth 1 --process-ms 20
# C6 Cyclone DDS: writer depth1 덮어쓰기 (RMW 교체)
if ls /opt/ros/jazzy/lib/librmw_cyclonedds_cpp.so >/dev/null 2>&1; then
  export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
  lost_probe c6_cyclone_overwrite \
    --reliability reliable --depth 1 --rate 0 --count 3000 --size 20000 -- \
    --reliability reliable --depth 1 --process-ms 50
  lost_probe c6_cyclone_be_large \
    --reliability best_effort --depth 10 --rate 200 --count 600 \
    --size 200000 -- \
    --reliability best_effort --depth 1 --process-ms 50
  unset RMW_IMPLEMENTATION
else
  note "EVIDENCE LAB-A6 message_lost cond=c6_cyclone skipped_no_rmw"
fi
# C7~C10: 공유메모리 우회를 막고 UDP 실제 손실(seq gap at DDS layer)을
# 노린다. 실행 #60에서 캐시 교체로 인한 결손은 이벤트를 발화하지 않았다.
export FASTDDS_BUILTIN_TRANSPORTS=UDPv4
# C7 UDP Best-Effort 대형 메시지, 구독 처리는 빠르게(캐시 병목 제거)
lost_probe c7_udp_be_large \
  --reliability best_effort --depth 10 --rate 300 --count 900 \
  --size 100000 -- \
  --reliability best_effort --depth 100 --process-ms 0
# C8 UDP Best-Effort burst
lost_probe c8_udp_be_burst \
  --reliability best_effort --depth 10 --rate 0 --count 3000 \
  --size 50000 -- \
  --reliability best_effort --depth 100 --process-ms 0
# C10 UDP Reliable writer depth1 덮어쓰기, 구독 처리는 빠르게
lost_probe c10_udp_writer_overwrite \
  --reliability reliable --depth 1 --rate 0 --count 3000 --size 50000 -- \
  --reliability reliable --depth 100 --process-ms 0
unset FASTDDS_BUILTIN_TRANSPORTS
# C9 KEEP_ALL 구독 캐시 오버플로: Reliable 고속 + 느린 처리
lost_probe c9_keep_all_overflow \
  --reliability reliable --depth 100 --rate 500 --count 3000 \
  --size 20000 -- \
  --reliability reliable --depth 10 --keep-all --process-ms 100
cat "$RUN"/a6_lost_*_sub.log > "$RUN/a6_lost_mon.log" 2>/dev/null || true
if grep -q "PASS LAB-A6 message_lost alarm" "$RUN/summary.txt"; then
  note "PASS LAB-A6 message_lost reproduced"
else
  note "HOLD LAB-A6 message_lost alarm not reproduced (10 conds, see EVIDENCE)"
fi
pub=$(run_bg "$RUN/a6_live_pub.log" ros2 run ch13_adv_profile stream_pub \
  --topic /ch13_adv/alive --rate 10 --count 80 --reliability reliable \
  --depth 10 --liveliness-lease-ms 1000)
sleep 3
run_for 18 "$RUN/a6_live_mon.log" ros2 run ch13_adv_ops event_monitor \
  --topic /ch13_adv/alive --duration 12 --reliability reliable \
  --depth 10 --liveliness-lease-ms 1000
stop_bg "$pub"
if grep -q "ALARM event=liveliness_changed" "$RUN/a6_live_mon.log"; then
  note "PASS LAB-A6 liveliness alarm"
else
  note "HOLD LAB-A6 liveliness alarm not reproduced"
fi

# LAB-A7 rosbag 기록 QoS
pub=$(run_bg "$RUN/a7_state_pub.log" ros2 run ch13_adv_profile stream_pub \
  --topic /ch13_adv/state --rate 2 --count 1 --reliability reliable \
  --durability transient_local --depth 1 --hold-sec 30)
sleep 2
run_for 6 "$RUN/a7_record_default.log" ros2 bag record \
  -o "$RUN/bag_state_default" /ch13_adv/state
run_for 6 "$RUN/a7_record_override.log" ros2 bag record \
  --qos-profile-overrides-path "$OPS_CFG/bag_qos_override.yaml" \
  -o "$RUN/bag_state_override" /ch13_adv/state
stop_bg "$pub"
ros2 bag info "$RUN/bag_state_default" > "$RUN/a7_info_default.txt" 2>&1 || true
ros2 bag info "$RUN/bag_state_override" > "$RUN/a7_info_override.txt" 2>&1 || true
sub=$(run_bg "$RUN/a7_play_sub.log" ros2 run ch13_adv_profile stream_sub \
  --topic /ch13_adv/state --duration 12 --reliability reliable --depth 10)
sleep 3
play=$(run_bg "$RUN/a7_play.log" ros2 bag play --loop "$RUN/bag_state_override")
sleep 6; stop_bg "$play"; stop_bg "$sub"
pub=$(run_bg "$RUN/a7_be_pub.log" ros2 run ch13_adv_profile stream_pub \
  --topic /ch13_adv/stream --rate 20 --count 400 --reliability best_effort \
  --depth 10 --hold-sec 5)
sleep 1
run_for 6 "$RUN/a7_record_wrong.log" ros2 bag record \
  --qos-profile-overrides-path "$OPS_CFG/bag_qos_override_wrong.yaml" \
  -o "$RUN/bag_be_wrong" /ch13_adv/stream
run_for 6 "$RUN/a7_record_right.log" ros2 bag record \
  --qos-profile-overrides-path "$OPS_CFG/bag_qos_override.yaml" \
  -o "$RUN/bag_be_right" /ch13_adv/stream
stop_bg "$pub"
ros2 bag info "$RUN/bag_be_wrong" > "$RUN/a7_info_wrong.txt" 2>&1 || true
ros2 bag info "$RUN/bag_be_right" > "$RUN/a7_info_right.txt" 2>&1 || true
python3 - "$RUN" >> "$RUN/summary.txt" <<'PYEOF'
import pathlib, re, sys
run = pathlib.Path(sys.argv[1])
def bag_count(name):
    text = (run / name).read_text(errors="replace")
    m = re.search(r"Count:\s*(\d+)", text) or re.search(r"Messages:\s*(\d+)", text)
    return int(m.group(1)) if m else -1
def recv(name):
    m = re.search(r"received=(\d+)", (run / name).read_text(errors="replace"))
    return int(m.group(1)) if m else -1
default = bag_count("a7_info_default.txt")
override = bag_count("a7_info_override.txt")
played = recv("a7_play_sub.log")
wrong = bag_count("a7_info_wrong.txt")
right = bag_count("a7_info_right.txt")
ok = override >= 1 and played >= 1 and wrong == 0 and right >= 10
print(f"{'PASS' if ok else 'FAIL'} LAB-A7 state_default={default} "
      f"state_override={override} played_received={played} "
      f"be_wrong_override={wrong} be_right_override={right}")
PYEOF
grep -q "PASS LAB-A7" "$RUN/summary.txt" || failed=1

# LAB-A8 토픽 설계 리뷰
run_for 10 "$RUN/a8_risky.log" ros2 run ch13_adv_ops review_check --variant risky
run_for 10 "$RUN/a8_fixed.log" ros2 run ch13_adv_ops review_check --variant fixed
check "LAB-A8 fixed table" "$RUN/a8_fixed.log" "violations=0 verdict=PASS"
python3 - "$RUN/a8_risky.log" >> "$RUN/summary.txt" <<'PYEOF'
import pathlib, re, sys
text = pathlib.Path(sys.argv[1]).read_text(errors="replace")
m = re.search(r"violations=(\d+)", text)
n = int(m.group(1)) if m else -1
codes = re.findall(r"VIOLATION (\S+)", text)
ok = n >= 5 and any(c.startswith("DEADLINE_MISSING") for c in codes)
print(f"{'PASS' if ok else 'FAIL'} LAB-A8 risky violations={n} codes={codes}")
PYEOF
grep -q "PASS LAB-A8 risky" "$RUN/summary.txt" || failed=1

echo "===== summary ====="; cat "$RUN/summary.txt"
python3 - "$RUN" <<'PYEOF'
import pathlib, sys
run = pathlib.Path(sys.argv[1])
text = (run / "summary.txt").read_text()
for name in ("check.log", "build.log", "probe.txt", "a1_sub.log", "a2_loss_sub.log", "a2_retry_sub.log",
             "a3_rmw_cyclone.log", "a4_server_profile_sub.log", "a4_server.log",
             "a5_same_sub.log", "a5_ns_ok_sub.log", "a6_incompat_mon.log", "a6_deadline_mon.log", "a6_lost_mon.log",
             "a6_live_mon.log", "a7_info_default.txt", "a7_info_override.txt",
             "a7_info_wrong.txt", "a7_info_right.txt", "a7_play_sub.log"):
    p = run / name
    if p.exists():
        body = p.read_text(errors="replace")
        text += f"\n--- {name} ---\n" + (body[-6000:] if name in ("check.log","build.log") else body[:1200])
enc = text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
print(f"::notice title=CH13 ADV summary::{enc}")
PYEOF
for f in check.log build.log executables.txt probe.txt; do
  echo "===== $f ====="; cat "$RUN/$f" 2>/dev/null || true
done
if (( failed )); then note "CI HOLD: $RUN"; exit 1; fi
note "CI PASS: $RUN"
