#!/usr/bin/env bash
# C++ 문법 강의 G2 검수 브랜치 전용 진입점: 기존 Executor CI 워크플로를 재사용한다.
# 정답본은 올리지 않는다(해시 대조). CI는 Public Lab에서만 돌린다.
set -e -o pipefail
cd "$(dirname "$0")/.."
mkdir -p results/ci_cpp_grammar
python3 tools/verify_cpp_grammar.py 2>&1 | tee results/ci_cpp_grammar/summary.txt
echo "::notice::$(tr '\n' '|' < results/ci_cpp_grammar/summary.txt)"
