#!/bin/sh
set -e
cd "$(dirname "$0")/.."
python3 -c "import sys,numpy;print(sys.version);print('numpy',numpy.__version__)"
python3 src/check_demos.py --numpy-only
python3 tools/run_notebook.py
python3 -m pytest tests/ -v || echo 'TODO 미완성 시 제공 테스트 입력 계약 6+회전 검증 3 PASS·15 NotImplementedError 실패와 학생 skip 2건은 정상'
