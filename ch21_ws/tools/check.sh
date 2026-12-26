#!/bin/sh
set -e
cd "$(dirname "$0")/.."
python3 -c "import sys,numpy;print(sys.version);print('numpy',numpy.__version__)"
python3 src/check_demos.py --numpy-only
python3 tools/run_notebook.py
python3 -m unittest discover -s test -v || echo 'TODO 미완성 시 단위 테스트 FAIL은 정상'
