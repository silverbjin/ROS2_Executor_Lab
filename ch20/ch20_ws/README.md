# CH20 통합 실습 워크스페이스 (Starter)

통합 4 = CH20 이론 + CH24 뒷부분(축 복원·쿼터니언 생성).
전체 420분(강의 210분+실습 210분), 슬라이드 55장
(개념 다리 N-01~N-13 포함). 표기: 쿼터니언
(w,x,y,z) 고정, ROS2·scipy 순서는 (x,y,z,w)이며 변환
지점마다 명시한다. 합성 q2⊗q1이 R2R1에 대응한다(오른쪽
먼저 적용). 손 계산 먼저, NumPy 검산은 그 다음이다.

- `python3 src/check_demos.py --numpy-only`와
  `python3 tools/run_notebook.py`는 TODO 완성 전에도 PASS가 정상이다.
- 인자 없는 check_demos와 제공 테스트 30케이스는
  `src/quaternion.py` TODO-1~3, `src/eigen_lab.py` TODO-4,
  `src/axis_angle.py` TODO-5 완성 후 PASS에 도달하며,
  미완성 시 입력 계약 7케이스 PASS·나머지 23케이스
  NotImplementedError 실패가 정상이다.
- pytest 실행은 워크스페이스 루트에서
  `python3 -m pytest tests/ -v`로 고정한다. import 경로는 루트
  `conftest.py`가 src/를 sys.path에 추가해 고정한다.
  `tests/test_quaternion_eigen.py`는 판정 공개·수정 금지
  (30케이스: 쿼터니언 8+SLERP 4+고유값 5+축 복원 6+입력
  계약 7), `tests/test_quaternion_eigen_student.py`는 TODO-6
  작성 틀(skip 2개, skip은 PASS가 아니다). eig 순서·고유벡터
  부호는 집합·잔차로 판정한다.
- 선택 시각화 노트북 `notebooks/20_visual_simulation.ipynb`는
  개념 확인용이며 판정·평가에서 제외한다. Matplotlib가 없으면
  수치 표로 폴백한다.
- 노트북 `notebooks/20_quaternion_eigen.ipynb`는 출력 제거
  Starter이다. TODO 셀 placeholder를 완성하고 주석 assert를
  풀어 판정한다. scipy 셀은 해설 한정·선택·평가 제외이며
  없으면 skip한다. 재현 기준은 커널 재시작(Restart & Run All)이다.
- `src/rotation.py`는 통합 2 완성본 중 rot_x/y/z 동봉분이다.
- 판정은 ==가 아니라 allclose/isclose. SLERP는 부호 뒤집기·
  폴백을 포함하고, 축 복원은 회전 검증(직교성+det=+1)을
  먼저 거친다. SVD 응용·일반화 고유값은 예고·평가 제외다.
- 연습문제는 `exercises/`의 본문 30문항(문제+힌트)과
  자율학습 부록 13문항(평가 제외)이다.
