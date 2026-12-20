"""손실·지연 주입과 RMW 설정 규칙 (ROS 독립)."""
import xml.etree.ElementTree as ET

# RMW 구현 -> 벤더 설정 파일을 가리키는 환경변수
RMW_CONFIG_ENV = {
    "rmw_fastrtps_cpp": "FASTDDS_DEFAULT_PROFILES_FILE",
    "rmw_cyclonedds_cpp": "CYCLONEDDS_URI",
}


def deterministic_drop(seq, drop_pct):
    """결정적 손실 패턴: 같은 seq는 항상 같은 판정 (CI 재현성)."""
    if drop_pct <= 0:
        return False
    if drop_pct >= 100:
        return True
    return ((seq * 2654435761) >> 8) % 100 < drop_pct


def expected_received(sent, drop_pct, retry=False):
    if retry:
        return sent
    return sum(1 for seq in range(1, sent + 1)
               if not deterministic_drop(seq, drop_pct))


def check_xml_config(path):
    """벤더 설정 XML이 파싱 가능한지 검사한다. (ok, root_tag)"""
    try:
        root = ET.parse(path).getroot()
        return True, root.tag
    except Exception as exc:  # 파싱 실패는 검사 결과로 보고한다
        return False, str(exc)
