"""TODO-6 자기 판정 기록 틀. 손 계산 기준값과 L1 풀이 결과를 기록하라.

힌트: 손 계산을 먼저 기록하고 코드 결과와 allclose로 대조한다.
judgement에는 어떤 허용 오차로 같다고 판정했는지 근거를 적을 것.
관련 슬라이드: S-32~S-35(손 계산 주제), S-38(연습문제), S-40(재현·정리).
"""
RECORD = {
    "hand_calc": {"dot": None, "angle_deg": None, "cross": None, "projection": None},
    "exercise_L1": {},   # 문항 ID -> 내 답
    "judgement": "",     # allclose 판정 근거
}
