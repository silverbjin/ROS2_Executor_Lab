# 반드시 source scripts/ros_env.sh 로 실행 (각 터미널에서).
source /opt/ros/jazzy/setup.bash || return 1
source "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/ros_ws/install/setup.bash" || return 1
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-76}"
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
unset ROS_LOCALHOST_ONLY
