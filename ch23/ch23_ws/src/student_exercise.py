"""TODO-6 자기 판정 기록 틀.

손 계산 기준값(점·방향 앵커, 합성 병진 예측), 시간 측정 조건과
경향 해석(측정값 방향은 판정으로 기록하지 않는다), 연습문제 L1
배정 문항 풀이 결과를 기록하라.
판정은 ==가 아니라 allclose/isclose와 허용 오차 명시로 한다.
"""
RECORD = {
    "hand_calc": {"point_anchor": None, "direction_anchor": None,
                  "composition_translations": None},
    "timing": {"conditions": "", "inv_T_vs_inv": "", "solve_vs_inv": "",
               "interpretation": ""},
    "exercise_L1": {},   # 문항 ID -> 내 답
    "judgement": "",     # 앵커·계약·판정 분리 근거
}
