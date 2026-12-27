"""TODO-7 자기 판정 기록 틀.

손 계산 기준값(점·방향 앵커 쌍, 합성 순서 차이 노름 예측,
체인 앵커 p_base 예측), 왕복 맹점 재현 기록(뒤집힌 체인이
왕복을 통과하지만 앵커에서 실패하는 근거), 시간·잔차·왕복
오차 측정 기록(측정 조건 포함, 방향은 판정하지 않음),
연습문제 L1 배정 문항 풀이 결과를 기록하라.
판정은 ==가 아니라 allclose/isclose와 허용 오차 명시로 한다.
규약 표기(T_AB="B의 점을 A로")를 기록마다 명시하라.

힌트: 실행 전에 손 계산 예측을 먼저 적고, 실행 뒤 실제값과
나란히 비교하라. 측정값은 조건(크기·반복·seed 등)과 함께 적는다.
관련 슬라이드: S-30(점·방향 앵커), S-31(합성 순서),
S-32(체인 앵커), S-34(왕복 맹점), S-38(연습문제 사용법).
"""
RECORD = {
    # 손 계산 예측값 (실행 전에 기록)
    "hand_calc": {
        "point_anchor": None,
        "direction_anchor": None,
        "order_diff_norm_pred": None,
        "chain_p_base_pred": None,
    },
    # 왕복 맹점: 뒤집힌 체인의 왕복 결과와 앵커 결과
    "roundtrip_blind_spot": {
        "wrong_chain_roundtrip": None,
        "wrong_chain_anchor": None,
        "judgement": "",
    },
    # 측정 기록: 값과 함께 측정 조건을 남긴다 (방향은 판정하지 않음)
    "measurement_record": {
        "timing": {},
        "residual": {},
        "roundtrip_error": {},
        "conditions": "",
    },
    "exercise_L1": {},   # 문항 ID -> 내 답
    "judgement": "",     # 앵커·상대 판정 근거
}
