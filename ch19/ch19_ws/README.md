# CH19 통합 실습 워크스페이스 (Starter)

통합 3 = CH19 이론 + CH23 실습 + CH24 앞부분(체인·벡터화·왕복).
전체 360분(강의 150분+실습 210분). 규약: T_AB = "B의 점을 A로",
p_A = T_AB @ p_B, 합성 T_AC = T_AB @ T_BC(오른쪽 먼저 적용),
체인 p_base = T_base_link @ T_link_cam @ p_cam. 점 w=1,
방향 w=0(병진 미적용). 예시 p_cam은 x 전방·z 상방 예시 규약이며
ROS 카메라 광학 프레임(z 전방·x 우측·y 하방)과 다르다.
손 계산 먼저, NumPy 검산은 그 다음이다.

- `python3 src/check_demos.py --numpy-only`와
  `python3 tools/run_notebook.py`는 TODO 완성 전에도 PASS가 정상이다.
  시간·잔차 측정은 `--timing`, 왕복 오차는 `--error-record`로만
  RECORD 출력하며 방향·절대값을 판정하지 않는다.
- 인자 없는 check_demos와 제공 테스트 28케이스는
  `src/transform.py` TODO-1~3과 `src/coordinate_chain.py`
  TODO-4·5 완성 후 PASS에 도달하며, 미완성 시 입력 계약
  9케이스 PASS·나머지 19케이스 NotImplementedError 실패가 정상이다.
- pytest 실행은 워크스페이스 루트에서
  `python3 -m pytest tests/ -v`로 고정한다. import 경로는 루트
  `conftest.py`가 src/를 sys.path에 추가해 고정한다.
  `tests/test_se3_chain.py`는 판정 공개·수정 금지(28케이스:
  CH23 19+CH24 앞부분 8+피벗팅 1, 중복 정리),
  `tests/test_se3_chain_student.py`는 TODO-6 작성 틀(skip 2개,
  skip은 PASS가 아니다). 왕복 검증만으로는 합성 순서 오류를
  잡지 못하므로 앵커·순서 반례를 병행한다.
- 노트북 `notebooks/19_se3_chain.ipynb`는 출력 제거 Starter이다.
  TODO 셀 placeholder를 완성하고 주석 assert를 풀어 판정한다.
  측정 셀은 판정 제외이며 측정 조건을 기록한다. 재현 기준은
  커널 재시작(Restart & Run All)이다.
- `src/rotation.py`는 통합 2 완성본 중 rot_x/y/z 동봉분이다.
- 판정은 ==가 아니라 allclose/isclose. make_T·inv_T 전제는
  회전이 아닌 직교이며, 속도 우위를 단정하지 않는다.
  포즈 표현 3종·축-각 복원·쿼터니언 생성은 통합 4에서 다룬다.
  시각화는 선택·판정 제외다.
- 연습문제는 `exercises/`의 본문 30문항(문제+힌트)과
  자율학습 부록 27문항(평가 제외)이다.
