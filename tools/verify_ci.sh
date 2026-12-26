#!/usr/bin/env bash
# CH20 통합 검수 브랜치 전용 진입점: 기존 Executor CI 워크플로를 재사용한다.
set -e -o pipefail
cd "$(dirname "$0")/.."
need=""
python3 -c 'import numpy' >/dev/null 2>&1 || need="$need python3-numpy"
python3 -c 'import pytest' >/dev/null 2>&1 || need="$need python3-pytest"
if [ -n "$need" ]; then
  apt-get update -qq
  apt-get install -y --no-install-recommends $need
fi
python3 -c 'import pytest; print("pytest", pytest.__version__)'
exec bash tools/verify_ch20_merge_ci.sh
