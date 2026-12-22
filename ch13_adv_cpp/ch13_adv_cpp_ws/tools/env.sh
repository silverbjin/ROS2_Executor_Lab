# source tools/env.sh 로 사용한다. 본편 실습과 발견이 섞이지 않게 분리한다.
# 도메인 53은 Python판 ch13_adv_ws와 같은 값이다(같은 계약의 짝이므로).
source /opt/ros/jazzy/setup.bash
[ -f install/local_setup.bash ] && source install/local_setup.bash
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-53}"
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
