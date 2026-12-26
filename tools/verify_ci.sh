#!/usr/bin/env bash
# CH17 통합 검수 브랜치 전용 진입점: 기존 Executor CI 워크플로를 재사용한다.
set -e -o pipefail
cd "$(dirname "$0")/.."
if ! python3 -c 'import numpy' >/dev/null 2>&1; then
  apt-get update -qq
  apt-get install -y --no-install-recommends python3-numpy
fi
exec bash tools/verify_ch17_merge_ci.sh
