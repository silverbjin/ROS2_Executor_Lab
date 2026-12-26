"""TODO-7 자기 판정 기록 틀.

손 계산 기준값(인코딩·합성 순서 예측, SLERP t=0.25 각도
예측, 고유값 tr/det 검산), 이중 피복·부호 뒤집기 판정 기록,
축 부호 쌍 재현 기록(축만 뒤집으면 역회전이지만 R@axis는
통과하는 근거), 연습문제 L1 배정 문항 풀이 결과를 기록하라.
판정은 ==가 아니라 allclose/isclose와 허용 오차 명시로 하고,
eig 순서·고유벡터 부호는 집합·잔차로 판정한다.
쿼터니언 표기 (w,x,y,z)와 ROS2 대응 (x,y,z,w)를 기록마다 명시하라.
"""
RECORD = {
    "hand_calc": {"encoding_pred": None, "composition_pred": None,
                  "slerp_quarter_deg_pred": None,
                  "eigen_tr_det_check": None},
    "double_cover": {"sign_flip_judgement": "", "fallback": ""},
    "axis_sign_pair": {"axis_only_flip": None, "pair_flip": None,
                       "judgement": ""},
    "exercise_L1": {},   # 문항 ID -> 내 답
    "judgement": "",     # 앵커·집합 판정 근거
}
