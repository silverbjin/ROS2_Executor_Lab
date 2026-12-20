"""디스커버리·도메인·네임스페이스 설정 규칙 (ROS 독립)."""
import re


def validate_server_addr(addr):
    """'host:port' 형식과 포트 범위를 검사한다."""
    m = re.fullmatch(r"([A-Za-z0-9._-]+):(\d+)", addr or "")
    if not m:
        return False, "format"
    port = int(m.group(2))
    if not (1 <= port <= 65535):
        return False, "port"
    return True, m.group(1)


def validate_domain_id(domain_id):
    """ROS_DOMAIN_ID 유효 범위 0..232, 102 이상은 포트 충돌 주의."""
    if not (0 <= domain_id <= 232):
        return False, "range"
    if domain_id > 101:
        return True, "warn_port_range"
    return True, "ok"


def validate_namespace(ns):
    if not ns.startswith("/") or ns.endswith("/") and len(ns) > 1:
        return False, "format"
    if not re.fullmatch(r"/[A-Za-z0-9_/]+", ns):
        return False, "chars"
    return True, "ok"


def discovery_env(server_addr):
    """Discovery Server 클라이언트 환경변수 집합."""
    return {"ROS_DISCOVERY_SERVER": server_addr,
            "ROS_AUTOMATIC_DISCOVERY_RANGE": "OFF"}


def check_config(server_addr, domain_id, namespace):
    violations = []
    ok, _ = validate_server_addr(server_addr)
    if not ok:
        violations.append("SERVER_ADDR")
    ok, detail = validate_domain_id(domain_id)
    if not ok:
        violations.append("DOMAIN_ID")
    ok, _ = validate_namespace(namespace)
    if not ok:
        violations.append("NAMESPACE")
    return violations
