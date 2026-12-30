#!/usr/bin/env bash
# scipy 비교는 해설 한정·skip이며 판정·평가에서 제외한다
# (결과 assert 금지, 통합설계·CH20·CH22·CH24 선례).
set -u -o pipefail
cd "$(dirname "$0")/.."
mkdir -p results/ci_ch20_merge
LOG=results/ci_ch20_merge/summary.txt
: > "$LOG"
fail=0
python3 -c "import sys, numpy, pytest; print('Python', sys.version.split()[0]); print('NumPy', numpy.__version__); print('pytest', pytest.__version__)" | tee -a "$LOG"
python3 -c "import scipy; print('scipy', scipy.__version__, '(해설 한정, 판정 제외)')" 2>/dev/null | tee -a "$LOG" || echo "scipy 없음: 해설 셀 skip (판정·평가 제외)" | tee -a "$LOG"
python3 ch20_ws/src/check_demos.py --numpy-only 2>&1 | tee -a "$LOG" || fail=1
python3 ch20_ws/tools/run_notebook.py ch20_ws/notebooks/20_quaternion_eigen.ipynb 2>&1 | tee -a "$LOG" || fail=1
python3 ch20_ws/tools/run_notebook.py ch20_ws/notebooks/20_visual_simulation.ipynb 2>&1 | tee -a "$LOG" || fail=1
python3 tools/verify_boundary.py 2>&1 | tee -a "$LOG" || fail=1
python3 tools/verify_pytest_stub.py 2>&1 | tee -a "$LOG" || fail=1
python3 tools/verify_exercises_hash.py 2>&1 | tee -a "$LOG" || fail=1
if [ "$fail" -eq 0 ]; then echo "CH20_MERGE_CI PASS" | tee -a "$LOG"; else echo "CH20_MERGE_CI FAIL" | tee -a "$LOG"; fi
echo "::notice::$(tr '\n' '|' < "$LOG")"
exit $fail
