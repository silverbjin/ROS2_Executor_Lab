#!/usr/bin/env bash
# Run inside the independent Owner WSL2 workspace before sourcing its overlay.
set -eo pipefail
test -f /opt/ros/jazzy/setup.bash
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=94 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
unset ROS_LOCALHOST_ONLY ROS_STATIC_PEERS
test "$ROS_DISTRO" = jazzy
command -v ros2
command -v colcon
python3 -c 'import rclpy; from geometry_msgs.msg import Twist; from std_msgs.msg import Int64'
# Do not stop another workload or alter system configuration.
if ps -eo args | grep -E '[g]z sim|[g]azebo_demo[.]p08|[g]azebo_demo/p07' ; then
  echo 'Existing simulator or Ch09 run detected; admission denied' >&2
  exit 1
fi
echo 'Environment preflight PASS; graph admission is checked by run_demo.py'
