"""토픽별 권장 QoS와 deadline 초과 판정 규칙. ROS 없이도 시험할 수 있다.

권장값은 정답 암기가 아니라, 데이터 성격(최신성/확실성/늦은 접속)에서
정책을 끌어내는 연습을 위한 기준안이다.
"""

HEARTBEAT_PERIOD_S = 0.2
DEADLINE_S = 0.5

# 토픽 -> (reliability, durability, depth, 근거)
RECOMMENDED = {
    '/scan': ('best_effort', 'volatile', 5,
              '센서 스트림은 최신값이 중요하고 일부 유실은 무방하다'),
    '/cmd_vel': ('reliable', 'volatile', 10,
                 '명령은 놓치면 안 되지만 옛 명령을 늦게 받는 것도 위험하다'),
    '/map': ('reliable', 'transient_local', 1,
             '한 번 발행되는 상태라 늦게 접속한 노드도 받아야 한다'),
    '/battery_state': ('reliable', 'volatile', 10,
                       '상태 변경을 놓치지 않는 쪽이 중요하고 주기 발행이라 보관할 필요가 없다'),
    '/image': ('best_effort', 'volatile', 5,
               '영상 프레임은 늦게 도착한 옛 프레임의 가치가 낮다'),
}


def recommend(topic):
    """권장 (reliability, durability, depth, 근거)를 돌려준다."""
    if topic not in RECOMMENDED:
        raise ValueError(f'unknown topic: {topic}')
    return RECOMMENDED[topic]


def check_design(design):
    """설계안 dict(토픽 -> (reliability, durability))의 문제 목록을 돌려준다.

    권장안과 다르면 무조건 틀린 것은 아니지만, 근거를 설명할 수 있어야
    하므로 차이 자체를 문제로 보고해 검토하게 한다.
    """
    problems = []
    for topic, (reliability, durability) in sorted(design.items()):
        if topic not in RECOMMENDED:
            problems.append(f'{topic}: 설계 대상 토픽이 아닙니다')
            continue
        want_rel, want_dur, _depth, _why = RECOMMENDED[topic]
        if reliability != want_rel:
            problems.append(
                f'{topic}: reliability={reliability} (권장 {want_rel})')
        if durability != want_dur:
            problems.append(
                f'{topic}: durability={durability} (권장 {want_dur})')
    return problems


def deadline_missed(last_seen_s, now_s, deadline_s=DEADLINE_S):
    """마지막 수신 뒤 deadline을 넘겼는지 판정한다.

    경계값(정확히 deadline만큼 지남)은 아직 초과가 아니다. 계약은
    "deadline 안에 갱신"이므로, 넘는 순간부터 위반으로 본다.
    """
    return (now_s - last_seen_s) > deadline_s
