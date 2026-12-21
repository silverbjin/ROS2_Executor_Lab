# source tools/env.sh 로 사용한다. Python판과 같은 도메인 분리 원칙.
source /opt/ros/jazzy/setup.bash
[ -f install/local_setup.bash ] && source install/local_setup.bash
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-44}"
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
