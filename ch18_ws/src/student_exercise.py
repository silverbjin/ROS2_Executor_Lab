"""TODO-6 자기 판정 기록 틀.

손 계산 기준값(앵커 쌍, 순서 차이 노름 예측), 성질 테스트 맹점
재현 기록(부호 반전·전치 구현이 통과하는 성질과 실패하는 앵커),
연습문제 L1 배정 문항 풀이 결과를 기록하라.
판정은 ==가 아니라 allclose/isclose와 허용 오차 명시로 한다.
"""
RECORD = {
    "hand_calc": {"anchors": {}, "order_diff_norm_pred": None},
    "blind_spot": {"sign_flip_passes": [], "sign_flip_fails": [],
                   "transpose_passes": [], "transpose_fails": []},
    "exercise_L1": {},   # 문항 ID -> 내 답
    "judgement": "",     # 앵커·임계값 판정 근거
}
