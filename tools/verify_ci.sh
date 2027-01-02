#!/usr/bin/env bash
# LV2-D01 CI 전용 진입점: 기존 Executor CI 워크플로를 재사용한다.
set -e -o pipefail
trap 'echo "::error::LV2-D01 CI gate failed at line $LINENO"' ERR
echo "::notice::LV2-D01 CI gate start"
cd "$(dirname "$0")/.."
need=""
python3 -c 'import numpy' >/dev/null 2>&1 || need="$need python3-numpy"
python3 -c 'import pytest' >/dev/null 2>&1 || need="$need python3-pytest"
if [ -n "$need" ]; then
  apt-get update -qq
  apt-get install -y --no-install-recommends $need
fi
python3 -c 'import sys, numpy, pytest; print(sys.version); print("numpy", numpy.__version__); print("pytest", pytest.__version__)'
echo "::notice::LV2-D01 dependencies ready"
python3 -m compileall -q lv2/module-01/day-01/lv2_d01_response
echo "::notice::LV2-D01 compileall PASS"
cd lv2/module-01/day-01/lv2_d01_response
python3 - <<'PY'
import json
from pathlib import Path

notebook = json.loads(Path("notebooks/response_exploration.ipynb").read_text(encoding="utf-8"))
outputs = sum(len(cell.get("outputs", [])) for cell in notebook["cells"])
assert outputs == 0, outputs
rows = Path("data/fallback_response.csv").read_text(encoding="utf-8").strip().splitlines()
assert len(rows) == 802, len(rows)
print("notebook outputs=0 fallback_rows=801 PASS")
PY
set +e
PYTHONPATH=. python3 -m pytest -q -p no:cacheprovider > /tmp/lv2-d01-student-pytest.log 2>&1
rc=$?
set -e
cat /tmp/lv2-d01-student-pytest.log
echo "::notice::LV2-D01 pytest exit=$rc summary=$(tail -1 /tmp/lv2-d01-student-pytest.log)"
grep -q "7 failed, 1 passed" /tmp/lv2-d01-student-pytest.log
test "$rc" -ne 0
echo "::notice::LV2-D01 pytest TODO gate PASS"
python3 - <<'PY'
from pathlib import Path

root = Path.cwd()
text = chr(10).join(
    path.read_text(encoding="utf-8", errors="ignore")
    for path in root.rglob("*")
    if path.is_file() and path.suffix.lower() in {".md", ".py", ".html", ".ipynb", ".csv", ".txt", ".xml", ".cfg"}
)
leaks = [
    "1.264241", "1.986524", "37.2326", "1.646642", "6.666667",
    "4.5988", "2.199555", "2.857143", "1.907878", "1.732051",
    "3.627599", "Ku=12", "한계 이득 12", "강사용 정답",
    "lv2_d01_response_solution", "build_d01_slides",
]
found = [term for term in leaks if term in text]
print(f"::notice::LV2-D01 leak scan cwd={root} found={found}")
assert not found, found
print("student leak scan PASS")
PY
