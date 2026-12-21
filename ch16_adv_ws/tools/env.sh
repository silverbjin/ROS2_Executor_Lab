#!/usr/bin/env bash
# 사용법: source tools/env.sh
set +u; source /opt/ros/jazzy/setup.bash; set -u
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-47}"
export PYTHONUNBUFFERED=1
_ws="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [ -f "$_ws/install/local_setup.bash" ]; then
  set +u; source "$_ws/install/local_setup.bash"; set -u
fi
echo "ch16_adv_ws env ready (domain=$ROS_DOMAIN_ID)"
