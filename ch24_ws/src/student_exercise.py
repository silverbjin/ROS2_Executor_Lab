"""TODO-6 자기 판정 기록 틀.

손 계산 기준값(90도 앵커 체인·순서 반례 예측), 왕복 오차 측정
조건과 상대 판정 해석(오차 절대값은 판정으로 기록하지 않는다),
연습문제 L1 배정 문항 풀이 결과를 기록하라.
판정은 ==가 아니라 allclose/isclose와 허용 오차 명시로 한다.
"""
RECORD = {
    "hand_calc": {"chain_anchor": None, "reversed_anchor": None,
                  "p_base_prediction": None},
    "error_record": {"conditions": "", "max_mean": "",
                     "relative_judgement": "", "interpretation": ""},
    "exercise_L1": {},   # 문항 ID -> 내 답
    "judgement": "",     # 앵커·반례·부호 쌍·판정 분리 근거
}
