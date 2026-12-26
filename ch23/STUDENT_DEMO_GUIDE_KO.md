# CH23 학생 데모 가이드 R01
데모 D-01~D-11은 손 계산 재확인→구현→경계→판정·재현 순서로
진행합니다(D-04·D-05 시간·잔차 측정은 기록·해석 평가로 판정
분리, D-09 시각화는 선택·판정 제외, D-10 미래 참조 예고는
해설 한정). 각 데모마다 예상값을 먼저 기록하고
`python3 src/check_demos.py --numpy-only`, 노트북 셀 실행,
pytest 결과와 대조합니다.
- D-01 블록 구조·w·make_T, D-02 합성 순서, D-03 inv_T·앵커
  검증, D-04 inv_T 근거·시간 측정 기록, D-05 solve 대 inv,
  D-06 naive_gauss·피벗팅, D-07 최소자승·잔차 수직,
  D-08 모듈·테스트 분리, D-09 (선택) 시각화,
  D-10 (해설 한정) 미래 참조 예고, D-11 재현·제출
  (Restart & Run All)
규약·경계 계약(T_AB는 "B의 점을 A로", p_A=T_AB@p_B, 합성 T_AC=T_AB@T_BC(오른쪽 먼저 적용), 점 w=1/방향 w=0(법선 공변 단서), make_T·inv_T 입력 계약(shape·유한성·R 직교성·마지막 행, 위반 시 ValueError, 전제는 회전이 아닌 직교), 피벗 0·특이 행렬 ValueError, 잔차 수직 상대 임계값 1e-10, isclose/allclose 판정(배열 == 판정 금지), 시간·잔차 우위는 합격 판정·CI assert에서 제외, pytest skip은 PASS가 아님)을 데모마다 명세합니다.
