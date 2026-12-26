"""pytest 수집·스텁 상태 판정 (P03 §3.4).

수집 50케이스(제공 48+학생 placeholder 2), 제공 48건 전부
NotImplementedError·error 0, 학생 skip 2를 junitxml로 분류한다.
"""
import os, subprocess, sys, tempfile
import xml.etree.ElementTree as ET
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ch18_ws")
results = []
def check(name, ok, detail=""):
    results.append(ok); print(f"{'PASS' if ok else 'FAIL'} PYTEST {name} {detail}".rstrip())
def run(args):
    return subprocess.run([sys.executable, "-m", "pytest"] + args,
                          cwd=ROOT, capture_output=True, text=True)
collect = run(["--collect-only", "-q", "tests/"])
lines = [l for l in collect.stdout.splitlines() if "::" in l]
check("수집 50케이스", collect.returncode == 0 and len(lines) == 50,
      f"collected={len(lines)} rc={collect.returncode}")
with tempfile.TemporaryDirectory() as td:
    xml = os.path.join(td, "junit.xml")
    run(["tests/test_rotation.py", "-q", f"--junitxml={xml}"])
    root = ET.parse(xml).getroot()
    cases = root.findall(".//testcase")
    failures = [c for c in cases if c.find("failure") is not None]
    errors = [c for c in cases if c.find("error") is not None]
    nie = [c for c in failures
           if "NotImplementedError" in (c.find("failure").get("message") or "")
           or "NotImplementedError" in (c.find("failure").text or "")]
    check("제공 48건 전부 NotImplementedError", len(cases) == 48 and len(nie) == 48,
          f"cases={len(cases)} nie={len(nie)}")
    check("error 0건", len(errors) == 0, f"errors={len(errors)}")
    xml2 = os.path.join(td, "junit2.xml")
    run(["tests/test_rotation_student.py", "-q", f"--junitxml={xml2}"])
    root2 = ET.parse(xml2).getroot()
    cases2 = root2.findall(".//testcase")
    skipped = [c for c in cases2 if c.find("skipped") is not None]
    check("학생 placeholder skip 2", len(cases2) == 2 and len(skipped) == 2,
          f"cases={len(cases2)} skipped={len(skipped)}")
print(f"RESULT PASS={sum(results)} FAIL={len(results)-sum(results)}")
sys.exit(0 if all(results) else 1)
