#!/usr/bin/env bash
# Shared CI entry point. All runs sequential; no real actuators or network services.
set -e -o pipefail
cd "$(dirname "$0")/.."
RUN="results/ci_$(date -u +%Y%m%dT%H%M%SZ)_$$"
mkdir -p "$RUN"
trap 'rc=$?; printf "exit_code=%s\n" "$rc" > "$RUN/exit_status.txt"' EXIT
source /opt/ros/jazzy/setup.bash
set -u
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export PYTHONUNBUFFERED=1
{ date -u; uname -a; python3 --version; printf 'ROS_DISTRO=%s\nGITHUB_SHA=%s\n' "$ROS_DISTRO" "${GITHUB_SHA:-local}"; python3 -c 'import rclpy, tkinter, std_msgs, std_srvs; print("imports OK")'; dpkg-query -W 'ros-jazzy-rclpy' 'ros-jazzy-rmw-*' python3-tk xvfb; sha256sum demo/*.py tools/*.py tools/*.sh tests/*.py .github/workflows/*.yml; } 2>&1 | tee "$RUN/environment.txt"
python3 -m compileall -q demo tools tests
python3 -m unittest discover -s tests -v 2>&1 | tee "$RUN/unit.log"
# Continue across independent studies to recover all evidence in one CI run.
failed=0
for spec in basic:3 spin:1 application:2 threads:1 groups:1 work:1 process:1; do
  study="${spec%:*}"; repeat="${spec#*:}"
  if ! python3 tools/run_matrix.py --study "$study" --repeat "$repeat" --output "$RUN/$study.csv" 2>&1 | tee "$RUN/$study.log"; then failed=1; fi
  if [[ -s "$RUN/$study.csv" ]]; then
    if ! python3 tools/check_matrix.py "$RUN/$study.csv" --study "$study" --repeat "$repeat" 2>&1 | tee "$RUN/${study}_gate.log"; then failed=1; fi
    if ! python3 tools/analyze_results.py "$RUN/$study.csv" --output "$RUN/${study}_summary.csv"; then failed=1; fi
  else
    printf 'HOLD: missing raw CSV\n' | tee "$RUN/${study}_gate.log"; failed=1
  fi
done
if ! python3 tools/run_future_ci.py "$RUN" 2>&1 | tee "$RUN/future_gate.log"; then failed=1; fi
if ! xvfb-run -a python3 tools/run_gui_ci.py --output "$RUN/gui.csv" 2>&1 | tee "$RUN/gui.log"; then failed=1; fi
if [[ -s "$RUN/gui.csv" ]]; then
  if ! python3 tools/check_matrix.py "$RUN/gui.csv" --study basic --repeat 1 2>&1 | tee "$RUN/gui_gate.log"; then failed=1; fi
else
  printf 'HOLD: missing GUI CSV\n' | tee "$RUN/gui_gate.log"; failed=1
fi
if (( failed )); then printf 'CI HOLD: %s\n' "$RUN"; exit 1; fi
printf 'CI PASS; WSLg and human acceptance remain separate: %s\n' "$RUN"
