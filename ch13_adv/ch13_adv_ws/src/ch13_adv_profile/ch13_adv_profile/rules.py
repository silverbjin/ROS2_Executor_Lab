"""센서 스트림 프로파일 설계 규칙 (ROS 독립).

주기·크기·최신성 요구로 QoS 프로파일을 정하는 판단 기준을 코드로 고정한다.
"""
STREAMS = {
    # name: rate_hz, size_kb, latest_only, late_joiner_needs_last, safety
    "camera": {"rate_hz": 30, "size_kb": 200, "latest_only": True,
               "late_joiner": False, "safety": False},
    "lidar": {"rate_hz": 10, "size_kb": 100, "latest_only": True,
              "late_joiner": False, "safety": False},
    "imu": {"rate_hz": 200, "size_kb": 1, "latest_only": True,
            "late_joiner": False, "safety": False},
    "state": {"rate_hz": 1, "size_kb": 1, "latest_only": False,
              "late_joiner": True, "safety": False},
    "command": {"rate_hz": 20, "size_kb": 1, "latest_only": False,
                "late_joiner": False, "safety": True},
}


def recommended_profile(stream):
    """스트림 특성에서 권장 프로파일을 도출한다."""
    s = STREAMS[stream]
    if s["latest_only"]:
        reliability, depth = "best_effort", 1
    else:
        reliability, depth = "reliable", 10
    durability = "transient_local" if s["late_joiner"] else "volatile"
    deadline_ms = int(1000 / s["rate_hz"] * 3) if s["safety"] else 0
    return {"reliability": reliability, "durability": durability,
            "history": "keep_last", "depth": depth,
            "deadline_ms": deadline_ms}


def designed_table():
    return {name: recommended_profile(name) for name in STREAMS}


def default_table():
    """전부 기본값으로 둔 표 — 설계 없는 선택의 대표형."""
    return {name: {"reliability": "reliable", "durability": "volatile",
                   "history": "keep_last", "depth": 10, "deadline_ms": 0}
            for name in STREAMS}


def check_design(table):
    """설계표를 규칙으로 검사해 위반 코드 목록을 돌려준다."""
    violations = []
    for name, s in STREAMS.items():
        p = table.get(name)
        if p is None:
            violations.append(f"MISSING:{name}")
            continue
        if s["latest_only"] and p["reliability"] == "reliable":
            violations.append(f"RELIABILITY:{name}")
        if s["latest_only"] and p["depth"] > 2:
            violations.append(f"DEPTH:{name}")
        if s["late_joiner"] and p["durability"] != "transient_local":
            violations.append(f"DURABILITY:{name}")
        if s["safety"] and not p.get("deadline_ms"):
            violations.append(f"DEADLINE:{name}")
        if p.get("history") == "keep_all":
            violations.append(f"HISTORY:{name}")
    return violations


def parse_payload(data):
    """'seq=<n> t=<epoch> pad=...' 페이로드를 (seq, t)로 읽는다."""
    seq = t = None
    for tok in data.split():
        if tok.startswith("seq="):
            seq = int(tok[4:])
        elif tok.startswith("t="):
            t = float(tok[2:])
    return seq, t


def summarize(ages_ms, received, sent_hint=0):
    if not ages_ms:
        return {"received": 0, "mean_age_ms": 0.0, "p95_age_ms": 0.0,
                "stale": 0}
    ordered = sorted(ages_ms)
    p95 = ordered[min(len(ordered) - 1, int(len(ordered) * 0.95))]
    return {"received": received,
            "mean_age_ms": sum(ages_ms) / len(ages_ms),
            "p95_age_ms": p95,
            "stale": sum(1 for a in ages_ms if a > 500)}
