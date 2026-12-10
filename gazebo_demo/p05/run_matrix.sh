#!/usr/bin/env bash
# Run only in an isolated Gazebo-only WSL2 session, never connected to hardware.
set -eo pipefail
cd "$(dirname "$0")"
if [ "$#" -lt 1 ]; then echo "Usage: bash run_matrix.sh OUTPUT_DIR [single default split ...]" >&2; exit 2; fi
out=$(realpath -m "$1"); shift
if [ "$#" -eq 0 ]; then set -- single default split; fi
for m in "$@"; do case "$m" in single|default|split) ;; *) exit 2;; esac; done
mkdir "$out"
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=89 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST TURTLEBOT3_MODEL=waffle_pi
unset ROS_LOCALHOST_ONLY
export GZ_SIM_RESOURCE_PATH="/opt/ros/jazzy/share/turtlebot3_gazebo/models:${GZ_SIM_RESOURCE_PATH:-}"
export GALLIUM_DRIVER=d3d12 MESA_D3D12_DEFAULT_ADAPTER_NAME=NVIDIA
git rev-parse HEAD >"$out/source_commit.txt"
sha256sum model.py stop_demo.py restaurant.sdf run_matrix.sh test_contract.py >"$out/source.sha256"
python3 -m unittest -v test_contract >"$out/unit.log" 2>&1
python3 -m py_compile model.py stop_demo.py
# refuse concurrent ROS/Gazebo test rather than touch other processes
if ps -eo comm,args | awk '$1!="awk" && ($1=="gz" || $1=="ruby" || $1=="ros2") && /gz sim|ros2 launch/ {found=1} END {exit !found}'; then echo BUSY; exit 3; fi
pids=()
cleanup(){
  local p
  for ((i=${#pids[@]}-1; i>=0; i--)); do
    p=${pids[i]}
    kill -INT -- "-$p" 2>/dev/null || true
    for j in $(seq 1 8); do kill -0 -- "-$p" 2>/dev/null || break; sleep .25; done
    if kill -0 -- "-$p" 2>/dev/null; then kill -TERM -- "-$p" 2>/dev/null || true; sleep .5; fi
    if kill -0 -- "-$p" 2>/dev/null; then kill -KILL -- "-$p" 2>/dev/null || true; fi
    local rc=0
    wait "$p" || rc=$?
    echo "$p $rc" >>"$trial/exit_codes.txt"
  done
  pids=()
}
trap cleanup EXIT
n=0
for mode in "$@"; do
  n=$((n+1))
  trial="$out/$(printf '%02d' "$n")-$mode"
  mkdir "$trial"
  export GZ_PARTITION="ch09_p05_$_$n"
  setsid gz sim -r -s -v 2 "$PWD/restaurant.sdf" >"$trial/server.log" 2>&1 &
  pids+=("$!")
  sleep 2
  setsid gz sim -g -v 2 >"$trial/gui.log" 2>&1 &
  pids+=("$!")
  setsid ros2 launch turtlebot3_gazebo spawn_turtlebot3.launch.py x_pose:=0.0 y_pose:=0.0 >"$trial/bridge.log" 2>&1 &
  pids+=("$!")
  rc=0
  timeout 45s python3 stop_demo.py --mode "$mode" --out "$trial/trace" >"$trial/console.log" 2>&1 || rc=$?
  echo "$rc" >"$trial/demo_rc.txt"
  cat "$trial/console.log"
  cleanup
  echo "TRIAL=$n MODE=$mode RC=$rc"
  if [ "$rc" -ne 0 ]; then tail -20 "$trial/server.log"; tail -20 "$trial/bridge.log"; exit "$rc"; fi
done
