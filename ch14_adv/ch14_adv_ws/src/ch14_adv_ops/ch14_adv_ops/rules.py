"""LAB-A7/A8 판정 로직. ROS 없이 시험한다.

운영 기준(계약 고정값): 동적 변환 발행 주기 5 Hz 이상, 최신 변환
나이 0.5 s 이하, map->odom->base_link 체인 연결. 재시도는 지수
백오프(0.5 s부터 2배, 상한 4 s)를 쓴다.
"""

MIN_RATE_HZ = 5.0
MAX_AGE_S = 0.5
BACKOFF_BASE_S = 0.5
BACKOFF_CAP_S = 4.0


def backoff_delays(max_attempts, base_s=BACKOFF_BASE_S, cap_s=BACKOFF_CAP_S):
    """시도 사이 대기 시간 목록. max_attempts=4이면 [0.5, 1.0, 2.0]."""
    delays = []
    delay = base_s
    for _ in range(max(0, max_attempts - 1)):
        delays.append(min(delay, cap_s))
        delay *= 2.0
    return delays


def health_verdict(rate_hz, age_s, chain_ok,
                   min_rate_hz=MIN_RATE_HZ, max_age_s=MAX_AGE_S):
    """(통과 여부, 위반 사유 목록). 사유는 rate/age/chain 중 해당 항목."""
    reasons = []
    if rate_hz < min_rate_hz:
        reasons.append("rate")
    if age_s > max_age_s:
        reasons.append("age")
    if not chain_ok:
        reasons.append("chain")
    return (not reasons, reasons)


def chain_ok(present_edges, chain=("map", "odom", "base_link")):
    """체인 인접 쌍이 모두 존재하는지. present_edges는 (부모, 자식) 집합."""
    return all((chain[i], chain[i + 1]) in present_edges
               for i in range(len(chain) - 1))
