"""QoS 이벤트 분류와 토픽 설계 리뷰 규칙 (ROS 독립)."""
EVENT_ACTIONS = {
    "incompatible_qos": "발행·구독 QoS 호환성 확인 (RxO)",
    "deadline_missed": "발행자 침묵·주기 저하 확인",
    "liveliness_changed": "발행자 생존·lease 확인",
    "message_lost": "손실 구간·depth·처리 지연 확인",
}


def _topic(name, pub_rel, sub_rel, history="keep_last", depth=10,
           deadline_ms=0, safety=False, durability="volatile",
           late_joiner=False):
    return {"name": name, "pub_reliability": pub_rel,
            "sub_reliability": sub_rel, "history": history, "depth": depth,
            "deadline_ms": deadline_ms, "safety": safety,
            "durability": durability, "late_joiner": late_joiner}


def risky_table():
    """위험이 주입된 설계표 (LAB-A8)."""
    return [
        _topic("/Camera/Image", "best_effort", "reliable", depth=50),
        _topic("/cmd_vel", "reliable", "reliable", safety=True),
        _topic("/map", "reliable", "reliable", durability="volatile",
               late_joiner=True),
        _topic("/scan", "best_effort", "best_effort", history="keep_all"),
        _topic("/odom", "reliable", "reliable", depth=1000),
    ]


def fixed_table():
    return [
        _topic("/camera/image", "best_effort", "best_effort", depth=1),
        _topic("/cmd_vel", "reliable", "reliable", safety=True,
               deadline_ms=150),
        _topic("/map", "reliable", "reliable",
               durability="transient_local", late_joiner=True),
        _topic("/scan", "best_effort", "best_effort", depth=5),
        _topic("/odom", "reliable", "reliable", depth=10),
    ]


def review(table):
    """설계표를 리뷰 규칙으로 검사해 위반 코드 목록을 돌려준다."""
    violations = []
    for t in table:
        name = t["name"]
        if name != name.lower():
            violations.append(f"NAME:{name}")
        if (t["pub_reliability"] == "best_effort"
                and t["sub_reliability"] == "reliable"):
            violations.append(f"RELIABILITY_MISMATCH:{name}")
        if t["history"] == "keep_all":
            violations.append(f"UNBOUNDED_HISTORY:{name}")
        if t["depth"] > 100:
            violations.append(f"DEPTH_EXCESS:{name}")
        if t["safety"] and not t["deadline_ms"]:
            violations.append(f"DEADLINE_MISSING:{name}")
        if t["late_joiner"] and t["durability"] != "transient_local":
            violations.append(f"DURABILITY_MISMATCH:{name}")
    return violations
