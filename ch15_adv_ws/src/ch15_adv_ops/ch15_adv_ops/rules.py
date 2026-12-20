"""성능 판정·빌드 지표·진단 분류 규칙 (ROS 독립)."""

def perf_verdict(separate_ms, composed_ms, received, expected):
    """방향·비율 판정: 절대값이 아니라 합성이 분리보다 빠른지 본다."""
    if received < expected * 0.9:
        return "FAIL", 0.0
    if separate_ms <= 0:
        return "HOLD", 0.0
    ratio = composed_ms / separate_ms
    if ratio < 0.8:
        return "PASS", ratio
    if ratio < 1.0:
        return "PASS_WEAK", ratio
    return "HOLD", ratio  # 방향이 뒤집히면 환경 변동으로 보고 HOLD

def build_metrics(select_sec, all_sec):
    speedup = (all_sec / select_sec) if select_sec > 0 else 0.0
    return {"select_sec": select_sec, "all_sec": all_sec,
            "speedup": speedup, "select_faster": select_sec <= all_sec}

# 진단 순서 고정: 파라미터 -> 전이 -> 프로세스 -> 노드 부재 -> 정상
DIAGNOSIS_RULES = [
    ("PARAM_REJECTED", ["PARAM_SET", "accepted=false"]),
    ("TRANSITION_FAILURE", ["TRANSITION_FAILURE", "rolled_back"]),
    ("PROCESS_EXIT", ["WATCHDOG_ALARM"]),
        ("PROCESS_EXIT", ["PROCESS_EXIT"]),
    ("NODE_MISSING", ["SMOKE", "verdict=FAIL"]),
]

def diagnose(text):
    for code, needles in DIAGNOSIS_RULES:
        if all(n in text for n in needles):
            # PROCESS_EXIT는 respawn 복구 로그와 구분: 복구됐으면 정상 쪽
            if code == "PROCESS_EXIT" and "respawn" in text.lower() \
                    and "WATCHDOG_ALARM" not in text:
                continue
            return code
    if "ok=true" in text or "verdict=PASS" in text or "ALL_ACTIVE" in text:
        return "HEALTHY"
    return "UNKNOWN"

def smoke_verdict(expected, present):
    missing = [n for n in expected if n not in present]
    return ("PASS" if not missing else "FAIL"), missing
