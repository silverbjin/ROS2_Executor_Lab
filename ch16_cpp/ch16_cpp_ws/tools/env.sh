# 사용법: source tools/env.sh
source /opt/ros/jazzy/setup.bash
[ -f install/setup.bash ] && source install/setup.bash
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-46}"
echo "ROS_DISTRO=$ROS_DISTRO ROS_DOMAIN_ID=$ROS_DOMAIN_ID"
