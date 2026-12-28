"""Student exercise stubs (TODO-2/TODO-3). Core nodes stay runnable so
the baseline demos work before the exercises are completed."""
# 힌트(TODO-2): 예외가 났을 때 안전 동작과 기록 중 무엇이 먼저여야 하는지, 그리고 예외를 어디까지 좁게 잡아야 콜백 밖으로 번지지 않는지 순서로 생각하라.
# 관련 슬라이드: 본편 S-17 「콜백 예외는 어디까지 번질까요?」, S-32 「재생 무수신과 노드 사망 — 조건을 나눠 봅니다」
# 힌트(TODO-3): 구현 전에 입력 분류 표부터 만들라. 허용되는 입력과 오류로 처리할 경계 입력을 나누고, ROS 통신과 분리된 순수 함수로 두면 단위 테스트로 계약을 확인할 수 있다.
# 관련 슬라이드: 본편 S-19 「테스트하기 쉬운 구조 — 판정 로직을 분리합니다」, S-24 「예측: 잘못된 공식이 테스트를 통과할까요?」


def compute_stop_distance_exercise(v, decel):
    """TODO-3: implement the P03 section 4 boundary contract.

    v is a speed magnitude, decel a deceleration magnitude.
    Negative speed, decel <= 0, NaN and infinity raise ValueError.
    """
    raise NotImplementedError("TODO-3: implement compute_stop_distance")


def safe_stop_on_fault(publish_cmd, log_error, fault):
    """TODO-2: publish the stop command first, then log the error.

    publish_cmd(speed) and log_error(message) are callables; fault is
    the caught exception. Return True when the stop was published.
    """
    raise NotImplementedError("TODO-2: implement the safety stop path")
