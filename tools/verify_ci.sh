#!/usr/bin/env bash
set -euo pipefail
sha256sum -c CI_SOURCE_SHA256SUMS
python3 - <<'PY'
import json
from pathlib import Path
root = Path("lv2/module-02/day-05")
leaks = ["lv2_d05_fk_solution", "강사용 정답", "build_d05_slides"]
for path in root.rglob("*"):
    if path.is_file() and path.suffix in {".md", ".py", ".html", ".ipynb", ".txt"}:
        text = path.read_text(encoding="utf-8", errors="ignore")
        for leak in leaks:
            assert leak not in text, (path, leak)
nb = json.loads((root / "lv2_d05_fk/notebooks/fk_exploration.ipynb").read_text(encoding="utf-8"))
outputs = [o for cell in nb["cells"] for o in cell.get("outputs", [])]
assert not outputs
print("leak check ok")
PY
python3 -c 'import pytest, numpy, matplotlib' >/dev/null 2>&1 || { apt-get update -qq; apt-get install -y --no-install-recommends python3-pytest python3-numpy python3-matplotlib; }
cd lv2/module-02/day-05/lv2_d05_fk
python3 -m pytest -q -p no:cacheprovider > /tmp/lv2-d05-pytest.log 2>&1 || true
cat /tmp/lv2-d05-pytest.log
grep -Eq "[0-9]+ failed" /tmp/lv2-d05-pytest.log
echo "LV2-D05 CI verification passed"
