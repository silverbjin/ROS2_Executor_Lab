#!/usr/bin/env bash
set -e -o pipefail
cd "$(dirname "$0")/.."
python3 -c 'import pytest' >/dev/null 2>&1 || { apt-get update -qq; apt-get install -y --no-install-recommends python3-pytest; }
python3 -m compileall -q lv2/module-01/day-03/lv2_d03_pid_sensor
cd lv2/module-01/day-03/lv2_d03_pid_sensor
set +e
PYTHONPATH=. python3 -m pytest -q -p no:cacheprovider > /tmp/lv2-d03-pytest.log 2>&1
rc=$?
set -e
cat /tmp/lv2-d03-pytest.log
grep -q "2 failed" /tmp/lv2-d03-pytest.log
test "$rc" -ne 0
python3 - <<'PY'
from pathlib import Path
root = Path.cwd()
text = chr(10).join(p.read_text(encoding='utf-8', errors='ignore') for p in root.rglob('*') if p.is_file() and p.suffix.lower() in {'.md','.py','.html','.csv','.xml'})
leaks = ['Kp 4.8','0.825V','CPR 1040','강사용 정답','lv2_d03_pid_sensor_solution','build_d03_slides']
found = [t for t in leaks if t in text]
print('leak scan found=', found)
assert not found
rows = Path('data/fallback_sensor.csv').read_text(encoding='utf-8').strip().splitlines()
assert len(rows) == 102, len(rows)
print('LV2-D03 CI PASS')
PY
