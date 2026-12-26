#!/usr/bin/env bash
set -u -o pipefail
cd "$(dirname "$0")/.."
mkdir -p results/ci_ch23
LOG=results/ci_ch23/summary.txt
: > "$LOG"
fail=0
python3 -c "import sys, numpy, pytest; print('Python', sys.version.split()[0]); print('NumPy', numpy.__version__); print('pytest', pytest.__version__)" | tee -a "$LOG"
python3 ch23_ws/src/check_demos.py --numpy-only 2>&1 | tee -a "$LOG" || fail=1
python3 ch23_ws/tools/run_notebook.py ch23_ws/notebooks/23_transform.ipynb 2>&1 | tee -a "$LOG" || fail=1
python3 tools/verify_boundary.py 2>&1 | tee -a "$LOG" || fail=1
python3 tools/verify_pytest_stub.py 2>&1 | tee -a "$LOG" || fail=1
python3 tools/verify_exercises_hash.py 2>&1 | tee -a "$LOG" || fail=1
if [ "$fail" -eq 0 ]; then echo "CH23_CI PASS" | tee -a "$LOG"; else echo "CH23_CI FAIL" | tee -a "$LOG"; fi
echo "::notice::$(tr '\n' '|' < "$LOG")"
exit $fail
