"""TODO-7 자기 판정 기록 틀.

손 계산 기준값(인코딩·합성 순서 예측, SLERP t=0.25 각도
예측, 고유값 tr/det 검산), 이중 피복·부호 뒤집기 판정 기록,
축 부호 쌍 재현 기록(축만 뒤집으면 역회전이지만 R@axis는
통과하는 근거), 연습문제 L1 배정 문항 풀이 결과를 기록하라.
판정은 ==가 아니라 allclose/isclose와 허용 오차 명시로 하고,
eig 순서·고유벡터 부호는 집합·잔차로 판정한다.
쿼터니언 표기 (w,x,y,z)와 ROS2 대응 (x,y,z,w)를 기록마다 명시하라.
힌트: 예측값을 먼저 적고 실측과 대조하는 순서로 기록한다.
관련 슬라이드: S-30(합성 순서 판정), N-04(프레임 체인),
S-33~S-34(SLERP 판정), N-06~N-08(SLERP 개념 다리),
S-37A/B(축 부호 쌍), N-11(복원 경계), S-38(연습문제), S-40(재현·정리).
"""
RECORD = {
    # 손 계산 예측 (실측 전에 기록)
    "hand_calc": {
        "encoding_pred": None,
        "composition_pred": None,
        "slerp_quarter_deg_pred": None,
        "eigen_tr_det_check": None,
    },
    # 이중 피복·부호 뒤집기 판정
    "double_cover": {"sign_flip_judgement": "", "fallback": ""},
    # 축 부호 쌍 재현 (축만 뒤집기 vs 쌍 뒤집기)
    "axis_sign_pair": {
        "axis_only_flip": None,
        "pair_flip": None,
        "judgement": "",
    },
    "exercise_L1": {},   # 문항 ID -> 내 답
    "judgement": "",     # 앵커·집합 판정 근거
}
