#!/usr/bin/env bash
# LAB 01, 02, 04. 실행한 테스트가 실패하면 0이 아닌 종료 상태로 전달.
set -euo pipefail
cd "$(dirname "$0")/.."
mode="${1:-all}"
case "$mode" in basic|python|cpp|all) ;; *) echo "사용법: $0 [basic|python|cpp|all]"; exit 2;; esac
mkdir -p runs
if [[ "$mode" == basic ]]; then
  python3 -m pytest tests/test_safety.py -k test_stop_distance -v --junitxml=runs/pytest_basic.xml
elif [[ "$mode" == python || "$mode" == all ]]; then
  python3 -m pytest tests/ -v --junitxml=runs/pytest_full.xml
fi
if [[ "$mode" == cpp || "$mode" == all ]]; then
  cmake -S cpp -B cpp/build
  cmake --build cpp/build -j2
  ctest --test-dir cpp/build --output-on-failure --no-tests=error --output-junit "$PWD/runs/ctest.xml"
fi
