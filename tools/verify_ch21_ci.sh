#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/.."
mkdir -p results/ci_ch21
LOG=results/ci_ch21/summary.txt
: > "$LOG"
fail=0
python3 -c "import sys, numpy; print('Python', sys.version.split()[0]); print('NumPy', numpy.__version__)" | tee -a "$LOG"
python3 ch21_ws/src/check_demos.py --numpy-only 2>&1 | tee -a "$LOG" || fail=1
python3 ch21_ws/tools/run_notebook.py ch21_ws/notebooks/21_vectors.ipynb 2>&1 | tee -a "$LOG" || fail=1
python3 tools/verify_boundary.py 2>&1 | tee -a "$LOG" || fail=1
python3 tools/verify_exercises_hash.py 2>&1 | tee -a "$LOG" || fail=1
if [ "$fail" -eq 0 ]; then echo "CH21_CI PASS" | tee -a "$LOG"; else echo "CH21_CI FAIL" | tee -a "$LOG"; fi
echo "::notice::$(tr '\n' '|' < "$LOG")"
exit $fail
