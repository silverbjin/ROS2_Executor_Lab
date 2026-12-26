#!/usr/bin/env bash
# 시간·잔차·왕복 오차 측정은 RECORD로만 기록하고 판정에서 제외한다
# (방향·절대값 assert 금지, 통합설계 §3·CH23·CH24 선례).
set -u -o pipefail
cd "$(dirname "$0")/.."
mkdir -p results/ci_ch19_merge
LOG=results/ci_ch19_merge/summary.txt
: > "$LOG"
fail=0
python3 -c "import sys, numpy, pytest; print('Python', sys.version.split()[0]); print('NumPy', numpy.__version__); print('pytest', pytest.__version__)" | tee -a "$LOG"
python3 ch19_ws/src/check_demos.py --numpy-only 2>&1 | tee -a "$LOG" || fail=1
python3 ch19_ws/src/check_demos.py --numpy-only --timing --error-record 2>&1 | grep '^RECORD' | tee -a "$LOG" || true
python3 ch19_ws/tools/run_notebook.py ch19_ws/notebooks/19_se3_chain.ipynb 2>&1 | tee -a "$LOG" || fail=1
python3 tools/verify_boundary.py 2>&1 | tee -a "$LOG" || fail=1
python3 tools/verify_pytest_stub.py 2>&1 | tee -a "$LOG" || fail=1
python3 tools/verify_exercises_hash.py 2>&1 | tee -a "$LOG" || fail=1
if [ "$fail" -eq 0 ]; then echo "CH19_MERGE_CI PASS" | tee -a "$LOG"; else echo "CH19_MERGE_CI FAIL" | tee -a "$LOG"; fi
echo "::notice::$(tr '\n' '|' < "$LOG")"
exit $fail
