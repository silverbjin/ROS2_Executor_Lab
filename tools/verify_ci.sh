#!/usr/bin/env bash
# CH13 검수 브랜치 전용 진입점: 기존 Executor CI 워크플로를 재사용한다.
set -e -o pipefail
cd "$(dirname "$0")/.."
if ! command -v colcon >/dev/null 2>&1; then
  apt-get update -qq
  apt-get install -y --no-install-recommends python3-colcon-common-extensions
fi
exec bash tools/verify_ch13_ci.sh
