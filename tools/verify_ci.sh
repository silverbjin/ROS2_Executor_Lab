#!/usr/bin/env bash
set -e -o pipefail
cd "$(dirname "$0")/.."
python3 -c 'import pytest' >/dev/null 2>&1 || { apt-get update -qq; apt-get install -y --no-install-recommends python3-pytest; }
python3 -m compileall -q lv2/module-02/day-08/lv2_d08_dynamics
cd lv2/module-02/day-08/lv2_d08_dynamics
set +e
PYTHONPATH=. python3 -m pytest -q -p no:cacheprovider > /tmp/lv2-d08-pytest.log 2>&1
rc=$?
set -e
cat /tmp/lv2-d08-pytest.log
grep -q "5 failed" /tmp/lv2-d08-pytest.log
test "$rc" -ne 0
python3 - <<'PY'
from pathlib import Path
root = Path.cwd()
text = chr(10).join(p.read_text(encoding='utf-8', errors='ignore') for p in root.rglob('*') if p.is_file() and p.suffix.lower() in {'.md','.py','.html','.csv','.xml','.ino'})
leaks = ['1.472622','0.115044','강사용 정답','lv2_d08_dynamics_solution','build_d08_slides']
found = [t for t in leaks if t in text]
print('leak scan found=', found)
assert not found
rows = Path('data/fallback_tracking.csv').read_text(encoding='utf-8').strip().splitlines()
assert len(rows) == 152, len(rows)
print('LV2-D08 CI PASS')
PY
