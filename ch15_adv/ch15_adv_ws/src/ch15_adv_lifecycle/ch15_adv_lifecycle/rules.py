"""기동 순서·되돌림 규칙 (ROS 독립). Nav2 매니저 패턴 모사."""
# 의존 순서: 센서 -> 인식 -> 계획 -> 제어 (앞이 먼저 active여야 한다)
STACK = ["sensor", "perception", "planner", "controller"]
DEPENDS = {"sensor": [], "perception": ["sensor"],
           "planner": ["perception"], "controller": ["planner"]}

def check_order(order):
    """순서표가 의존을 지키는지 위반 코드로 돌려준다."""
    violations, seen = [], set()
    for node in order:
        for dep in DEPENDS.get(node, []):
            if dep not in seen:
                violations.append(f"ORDER:{node}_before_{dep}")
        seen.add(node)
    for node in STACK:
        if node not in seen:
            violations.append(f"MISSING:{node}")
    return violations

def rollback_plan(configured, activated):
    """실패 시 되돌림: active는 역순 deactivate, inactive는 역순 cleanup."""
    plan = [("deactivate", n) for n in reversed(activated)]
    plan += [("cleanup", n) for n in reversed(configured)
             if n not in activated]
    plan += [("cleanup", n) for n in reversed(activated)]
    return plan

def shutdown_plan(order):
    """종료는 기동의 역순이다."""
    return [("deactivate", n) for n in reversed(order)] + \
           [("cleanup", n) for n in reversed(order)]

def classify_states(states):
    """상태 dict -> 전체 판정."""
    if all(s == "active" for s in states.values()):
        return "ALL_ACTIVE"
    if all(s == "unconfigured" for s in states.values()):
        return "ALL_UNCONFIGURED"
    return "PARTIAL"
