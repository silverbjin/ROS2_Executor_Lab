"""pytest 수집·스텁 상태 판정 (P03 계약).

수집 26케이스(제공 24+학생 placeholder 2), 제공 중 입력 계약
6+회전 검증 3케이스 PASS·15건 전부 NotImplementedError·error 0,
학생 skip 2를 junitxml로 분류한다.
"""
import os, subprocess, sys, tempfile
import xml.etree.ElementTree as ET
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ch24_ws")
results = []
def check(name, ok, detail=""):
    results.append(ok); print(f"{'PASS' if ok else 'FAIL'} PYTEST {name} {detail}".rstrip())
def run(args):
    return subprocess.run([sys.executable, "-m", "pytest"] + args,
                          cwd=ROOT, capture_output=True, text=True)
collect = run(["--collect-only", "-q", "tests/"])
lines = [l for l in collect.stdout.splitlines() if "::" in l]
check("수집 26케이스", collect.returncode == 0 and len(lines) == 26,
      f"collected={len(lines)} rc={collect.returncode}")
with tempfile.TemporaryDirectory() as td:
    xml = os.path.join(td, "junit.xml")
    run(["tests/test_coordinate_chain.py", "-q", f"--junitxml={xml}"])
    root = ET.parse(xml).getroot()
    cases = root.findall(".//testcase")
    failures = [c for c in cases if c.find("failure") is not None]
    errors = [c for c in cases if c.find("error") is not None]
    passed = [c for c in cases
              if c.find("failure") is None and c.find("error") is None
              and c.find("skipped") is None]
    nie = [c for c in failures
           if "NotImplementedError" in (c.find("failure").get("message") or "")
           or "NotImplementedError" in (c.find("failure").text or "")]
    check("입력 계약·회전 검증 9케이스 PASS", len(cases) == 24 and len(passed) == 9,
          f"cases={len(cases)} passed={len(passed)}")
    check("15건 전부 NotImplementedError", len(failures) == 15 and len(nie) == 15,
          f"failures={len(failures)} nie={len(nie)}")
    check("error 0건", len(errors) == 0, f"errors={len(errors)}")
    xml2 = os.path.join(td, "junit2.xml")
    run(["tests/test_coordinate_chain_student.py", "-q", f"--junitxml={xml2}"])
    root2 = ET.parse(xml2).getroot()
    cases2 = root2.findall(".//testcase")
    skipped = [c for c in cases2 if c.find("skipped") is not None]
    check("학생 placeholder skip 2", len(cases2) == 2 and len(skipped) == 2,
          f"cases={len(cases2)} skipped={len(skipped)}")
print(f"RESULT PASS={sum(results)} FAIL={len(results)-sum(results)}")
sys.exit(0 if all(results) else 1)
