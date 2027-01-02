#!/usr/bin/env bash
# 미니 프로젝트 CI 전용 진입점: 기존 Executor CI 워크플로를 재사용한다.
set -e -o pipefail
cd "$(dirname "$0")/.."
need=""
python3 -c 'import numpy' >/dev/null 2>&1 || need="$need python3-numpy"
python3 -c 'import pytest' >/dev/null 2>&1 || need="$need python3-pytest"
if [ -n "$need" ]; then
  apt-get update -qq
  apt-get install -y --no-install-recommends $need
fi
python3 -c 'import sys, numpy, pytest; print(sys.version); print("numpy", numpy.__version__); print("pytest", pytest.__version__)'
python3 mini-project/tools/verify_mini_project_ci.py
cd mini-project/mini_project
python3 -m pytest --collect-only -q
