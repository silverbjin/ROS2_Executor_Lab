"""XML에서 실행된 통합 테스트의 성공/의도한 실패를 확인."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

mode, directory, rc, result_rc = sys.argv[1:]
cases = []
for path in Path(directory).rglob("*.xml"):
    root = ET.parse(path).getroot()
    cases.extend(root.iter("testcase"))
targets = [c for c in cases if c.get("name", "").endswith("test_stop_distance_topic")]
if len(targets) != 1:
    raise SystemExit("FAIL: 통합 테스트 실행 증거가 정확히 1개가 아님")
target = targets[0]
bad = [c for c in cases if any(c.find(tag) is not None for tag in ("failure", "error", "skipped"))]
if mode == "normal":
    if int(rc) or int(result_rc) or bad:
        raise SystemExit("FAIL: 정상 통합 테스트 실패/미실행")
    print("PASS: 실제 ROS 2 topic round trip")
else:
    failure = target.find("failure")
    if (int(rc) == 0 or int(result_rc) == 0 or any(c is not target for c in bad) or
        failure is None or "OUTPUT_ENDPOINT_MISSING" not in ET.tostring(failure, encoding="unicode")):
        raise SystemExit("FAIL: 기대한 출력 토픽 누락 실패와 불일치")
    print("PASS (장애 검출): 실제 통합 테스트 FAIL, OUTPUT_ENDPOINT_MISSING 확인")
