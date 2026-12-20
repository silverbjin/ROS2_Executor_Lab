"""LAB-A1 표준 점검 규칙. ROS 없이 URDF 텍스트만으로 시험한다.

REP-105/103 관점의 최소 점검이다: 프레임 이름은 소문자 snake_case,
선행 슬래시 금지, 필수 프레임 존재, 고정 장착 센서는 축 정렬(rpy=0),
자식은 부모 하나만, 루트 base_link는 부모가 없어야 한다.
"""
import re
import xml.etree.ElementTree as ET

REQUIRED_FRAMES = ("base_link", "lidar_link", "camera_link",
                   "pan_link", "tilt_link", "ptz_camera_link")
NAME_PATTERN = re.compile(r"^[a-z][a-z0-9_]*$")
EPS = 1e-9


def _floats(text, default=(0.0, 0.0, 0.0)):
    if not text:
        return default
    values = [float(v) for v in text.split()]
    return tuple(values + [0.0] * (3 - len(values)))


def check_urdf_text(text):
    """URDF 텍스트를 점검해 위반 코드 목록을 반환한다. 빈 목록이면 준수."""
    root = ET.fromstring(text)
    links = [el.get("name", "") for el in root.findall("link")]
    violations = []
    for name in links:
        if not NAME_PATTERN.match(name):
            violations.append(f"NAME:{name}")
    for required in REQUIRED_FRAMES:
        if required not in links:
            violations.append(f"MISSING:{required}")
    parents = {}
    for joint in root.findall("joint"):
        parent = joint.find("parent").get("link")
        child = joint.find("child").get("link")
        if child in parents:
            violations.append(f"MULTIPARENT:{child}")
        parents[child] = parent
        origin = joint.find("origin")
        rpy = _floats(origin.get("rpy") if origin is not None else None)
        # 고정 장착 센서의 축이 REP-103(x 전방)과 어긋나면 통합 시
        # 좌표가 뒤집힌다. 회전 조인트의 origin rpy는 설계 선택이라 제외한다.
        if joint.get("type") == "fixed" and any(abs(v) > EPS for v in rpy):
            violations.append(f"AXIS:{child}")
    if "base_link" in parents:
        violations.append("ROOT:base_link")
    return violations
