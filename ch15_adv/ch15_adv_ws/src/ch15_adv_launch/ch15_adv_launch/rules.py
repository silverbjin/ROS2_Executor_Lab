"""구성 노드 집합·파라미터 우선순위·검증 규칙 (ROS 독립)."""
CONFIGS = {
    "minimal": {"/core"},
    "full": {"/core", "/sensors/sensor", "/planner"},
}
# 우선순위: 기본값 < YAML(/**) < YAML(노드 지정) < launch dict < CLI -p
LAYERS = ["default", "yaml_wildcard", "yaml_node", "launch", "cli"]
GAIN_RANGE = (0.0, 10.0)

def expected_nodes(config):
    return set(CONFIGS[config])

def check_node_set(config, observed):
    expected = expected_nodes(config)
    return {"missing": sorted(expected - set(observed)),
            "extra": sorted(set(observed) - expected),
            "ok": expected == set(observed)}

def resolve_param(values):
    """values: 층 이름 -> 값. 가장 높은 층의 값을 돌려준다."""
    winner = None
    for layer in LAYERS:
        if layer in values:
            winner = (layer, values[layer])
    return winner

def validate_gain(value):
    lo, hi = GAIN_RANGE
    if not (lo <= float(value) <= hi):
        return False, f"gain {value} out of range [{lo}, {hi}]"
    return True, "ok"

def recovery_policy(restarts, window_sec, max_restarts=3):
    """짧은 시간에 반복 크래시면 재시작을 멈추고 안전 정지로 넘긴다."""
    if restarts >= max_restarts and window_sec <= 60:
        return "STOP_AND_ALARM"
    return "RESPAWN"
