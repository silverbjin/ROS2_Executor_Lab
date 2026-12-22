# 새 터미널에서 source ~/ch13_cpp_ws/tools/env.sh 로 읽는다.
# Python판과 같은 도메인 분리 원칙(기본 도메인 13, LOCALHOST 디스커버리).
cd "$(dirname "${BASH_SOURCE[0]}")/.." || return 1
source /opt/ros/jazzy/setup.bash || return 1
source install/local_setup.bash || return 1
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-13}"
echo "ROS=$ROS_DISTRO DOMAIN=$ROS_DOMAIN_ID WS=$PWD"
ros2 pkg prefix ch13_basic
