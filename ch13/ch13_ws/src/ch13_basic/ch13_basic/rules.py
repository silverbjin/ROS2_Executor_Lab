"""QoS 호환성 판정 규칙. ROS 없이도 시험할 수 있다.

호환성은 "양쪽이 같은가"가 아니라 "구독자의 요구를 발행자가 만족하는가"이다.
구독자가 발행자보다 엄격한 요구를 하면 연결 자체가 맺어지지 않는다.
"""
from dataclasses import dataclass

# 요구의 강도를 숫자로 둔다. 숫자가 클수록 엄격한 요구이다.
RELIABILITY_LEVEL = {'best_effort': 0, 'reliable': 1}
DURABILITY_LEVEL = {'volatile': 0, 'transient_local': 1}

# 센서 발행자의 기본 프로파일. 노드 코드가 이 값을 읽어 QoSProfile을 만든다.
SENSOR_RELIABILITY = 'best_effort'
SENSOR_DURABILITY = 'volatile'
SENSOR_DEPTH = 5
PUBLISH_PERIOD_S = 0.5

# 합성 스캔 요약값. 실제 센서 없이도 매번 같은 순서로 재현하려고 고정한다.
MIN_RANGES_M = (1.20, 0.85, 2.40, 0.60)


@dataclass(frozen=True)
class Profile:
    """Reliability와 Durability만 담은 축소 프로파일."""

    reliability: str
    durability: str = 'volatile'

    def __post_init__(self):
        # 오타를 조용히 통과시키면 호환성 판정 자체를 믿을 수 없게 된다.
        if self.reliability not in RELIABILITY_LEVEL:
            raise ValueError(f'unknown reliability: {self.reliability}')
        if self.durability not in DURABILITY_LEVEL:
            raise ValueError(f'unknown durability: {self.durability}')


def compatible(pub, sub):
    """(연결 가능 여부, 사유)를 돌려준다.

    사유는 'OK', 'RELIABILITY', 'DURABILITY' 중 하나이다. 어느 정책에서
    막혔는지 알아야 ros2 topic info 출력과 대조해 고칠 곳을 찾을 수 있다.
    """
    if RELIABILITY_LEVEL[sub.reliability] > RELIABILITY_LEVEL[pub.reliability]:
        return False, 'RELIABILITY'
    if DURABILITY_LEVEL[sub.durability] > DURABILITY_LEVEL[pub.durability]:
        return False, 'DURABILITY'
    return True, 'OK'


def scan_summary(seq):
    """순번에 따라 합성 스캔 요약 문자열을 만든다."""
    min_range = MIN_RANGES_M[seq % len(MIN_RANGES_M)]
    return f'scan seq={seq} min_range={min_range:.2f}m'
