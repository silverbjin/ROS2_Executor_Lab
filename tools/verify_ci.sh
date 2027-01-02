#!/usr/bin/env bash
set -e -o pipefail
cd "$(dirname "$0")/.."
python3 -c 'import pytest' >/dev/null 2>&1 || { apt-get update -qq; apt-get install -y --no-install-recommends python3-pytest; }
python3 -m compileall -q lv2/module-01/day-04/lv2_d04_closed_loop
cd lv2/module-01/day-04/lv2_d04_closed_loop
set +e
PYTHONPATH=. python3 -m pytest -q -p no:cacheprovider > /tmp/lv2-d04-pytest.log 2>&1
rc=$?
set -e
cat /tmp/lv2-d04-pytest.log
grep -q "4 failed" /tmp/lv2-d04-pytest.log
test "$rc" -ne 0
python3 - <<'PY'
from pathlib import Path
root = Path.cwd()
text = chr(10).join(p.read_text(encoding='utf-8', errors='ignore') for p in root.rglob('*') if p.is_file() and p.suffix.lower() in {'.md','.py','.html','.csv','.xml','.ino'})
leaks = ['watchdog 0.5s','목표 제한 30','강사용 정답','lv2_d04_closed_loop_solution','build_d04_slides']
found = [t for t in leaks if t in text]
print('leak scan found=', found)
assert not found
rows = Path('data/fallback_closed_loop.csv').read_text(encoding='utf-8').strip().splitlines()
assert len(rows) == 602, len(rows)
print('LV2-D04 CI PASS')
PY
