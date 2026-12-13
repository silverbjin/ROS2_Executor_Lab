#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
stage=full
if [[ $# -eq 2 && "$1" == --stage ]]; then stage="$2"; elif [[ $# -ne 0 ]]; then exit 2; fi
[[ "$stage" == underlay || "$stage" == full ]] || exit 2
deny(){ echo "DENIED: $*" >&2; exit 2; }
. /etc/os-release
[[ "$VERSION_ID" == 24.04 ]] || deny OS
if [[ "$(uname -r)" != *microsoft* && "$(uname -r)" != *Microsoft* ]]; then
  [[ "${GITHUB_ACTIONS:-}" == true && "${CH12_PLATFORM:-}" == ci ]] || deny WSL2
fi
python3 -c 'from env_guard import check_env; print("RMW",check_env())' || deny environment
if ps -eo comm= | grep -Eq '^(gz|gzserver|gzclient|gazebo|nav2_controller|controller_server|bt_navigator)$'; then deny existing-simulation; fi
for p in rclpy rclcpp geometry_msgs std_msgs service_msgs action_msgs rosidl_default_generators rosidl_default_runtime; do ros2 pkg prefix "$p" || deny "$p"; done
if [[ "$stage" == underlay ]]; then
  if ros2 pkg prefix my_interfaces; then deny package-collision; fi
else
  expected="$(realpath ../ws/install)"
  actual="$(ros2 pkg prefix my_interfaces)"
  [[ "$(realpath "$actual")" == "$expected/"* ]] || deny overlay
fi
echo "PREFLIGHT_OK $stage"
ros2 topic echo --help
