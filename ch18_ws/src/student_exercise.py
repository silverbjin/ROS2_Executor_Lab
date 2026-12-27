"""TODO-6 자기 판정 기록 틀.

손 계산 기준값(앵커 쌍, 순서 차이 노름 예측), 성질 테스트 맹점
재현 기록(부호 반전·전치 구현이 통과하는 성질과 실패하는 앵커),
연습문제 L1 배정 문항 풀이 결과를 기록하라.
판정은 ==가 아니라 allclose/isclose와 허용 오차 명시로 한다.

힌트: 코드 실행 전에 손 계산 예측을 먼저 적고, 실행 결과와
대조한 판정 근거를 judgement에 남긴다. 맹점 기록은 통과한
성질과 실패한 앵커를 짝으로 적어야 의미가 있다.
관련 슬라이드: S-30(앵커 예상값 기록), S-32(합성 순서 판정),
S-36(pytest 성질 테스트의 맹점), S-38(연습문제 30문항).
"""
RECORD = {
    # 손 계산 기준값: 앵커 쌍과 합성 순서 차이 노름 예측
    "hand_calc": {
        "anchors": {},
        "order_diff_norm_pred": None,
    },
    # 성질 테스트 맹점 재현: 통과하는 성질 / 실패하는 앵커
    "blind_spot": {
        "sign_flip_passes": [],
        "sign_flip_fails": [],
        "transpose_passes": [],
        "transpose_fails": [],
    },
    "exercise_L1": {},   # 문항 ID -> 내 답
    "judgement": "",     # 앵커·임계값 판정 근거
}
