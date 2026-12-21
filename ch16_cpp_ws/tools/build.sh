#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
colcon build --symlink-install
echo "BUILD OK: source install/setup.bash"
