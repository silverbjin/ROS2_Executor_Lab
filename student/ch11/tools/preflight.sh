#!/usr/bin/env bash
set -eo pipefail
test "${ROS_DISTRO:-}" = jazzy
test "${ROS_DOMAIN_ID:-}" = 95
test "${ROS_AUTOMATIC_DISCOVERY_RANGE:-}" = LOCALHOST
for key in ROS_STATIC_PEERS ROS_LOCALHOST_ONLY ROS_DISCOVERY_SERVER FASTDDS_DEFAULT_PROFILES_FILE FASTRTPS_DEFAULT_PROFILES_FILE CYCLONEDDS_URI; do
  test -z "${!key:-}" || { echo "DENIED: conflicting $key"; exit 2; }
done
. /etc/os-release
test "$VERSION_ID" = 24.04
uname -r | grep -qi 'microsoft'
# Check for active simulation processes without terminating them.
if ps -eo comm= | grep -Eq '^(gz|gzserver|gzclient|gazebo|nav2_controller|controller_server|bt_navigator)$'; then
  echo 'DENIED: existing simulation/navigation workload'; exit 2
fi
for p in rclpy example_interfaces rcl_interfaces action_tutorials_py action_tutorials_cpp action_tutorials_interfaces action_msgs ros2action ros2topic ros2service ros2param; do
  ros2 pkg prefix "$p"
done
ros2 pkg executables action_tutorials_py
ros2 pkg executables action_tutorials_cpp
ros2 interface show example_interfaces/srv/AddTwoInts
ros2 interface show action_tutorials_interfaces/action/Fibonacci
ros2 action send_goal --help
ros2 topic echo --help
ros2 param list --help
ros2 param get --help
ros2 param set --help
python3 -c 'import rclpy,yaml; print("RMW",rclpy.get_rmw_implementation_identifier())'
