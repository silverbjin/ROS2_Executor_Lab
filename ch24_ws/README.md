# CH24 실습 워크스페이스 (Starter)

전체 180분 실습 중심(도입 35분+실습 145분). 규약: T_AB =
"B의 점을 A로", p_base = T_base_link @ T_link_cam @ p_cam
(오른쪽 먼저 적용). 예시 p_cam은 x 전방·z 상방 예시 규약이며
ROS 카메라 광학 프레임(z 전방·x 우측·y 하방)과 다르다.
점 w=1, 방향 w=0(병진 미적용). 미리 합성은 정적 전제이다.

- `python3 src/check_demos.py --numpy-only`와
  `python3 tools/run_notebook.py`는 TODO 완성 전에도 PASS가 정상이다.
  왕복 오차 측정은 `--error-record`로만 RECORD 출력하며 절대값을
  판정하지 않는다. scipy 결과도 판정하지 않는다.
- 인자 없는 check_demos와 제공 테스트 24케이스는
  `src/coordinate_chain.py` TODO-1~4 완성 후 PASS에 도달하며,
  미완성 시 입력 계약 6 + 회전 검증 3 PASS·나머지 15케이스
  NotImplementedError 실패가 정상이다.
- pytest 실행은 워크스페이스 루트에서
  `python3 -m pytest tests/ -v`로 고정한다. import 경로는 루트
  `conftest.py`가 src/를 sys.path에 추가해 고정한다.
  `tests/test_coordinate_chain.py`는 판정 공개·수정 금지(24케이스),
  `tests/test_coordinate_chain_student.py`는 TODO-5 작성 틀(skip 2개,
  skip은 PASS가 아니다).
- `src/rotation.py`(CH22 재사용분)와 `src/transform.py`(CH23
  make_T·inv_T)는 완성본 동봉이며 수정 금지이다.
- 노트북 `notebooks/24_chain.ipynb`는 출력 제거 Starter이다.
  TODO 셀 placeholder를 완성하고 주석 assert를 풀어 판정한다.
  오차 기록 셀은 판정 제외이며 측정 조건을 기록한다. scipy 셀은
  해설·선택이며 없으면 skip한다.
  `%%writefile ../src/coordinate_chain.py`는 노트북이 notebooks/에
  있고 cwd가 그 폴더일 때만 성립하는 선택 절차이며, 기본 경로는
  워크스페이스 모듈 직접 완성이다. 재현 기준은 커널 재시작
  (Restart & Run All)이다.
- 판정은 ==가 아니라 allclose/isclose. 왕복 복원만으로 체인
  정확성을 단정하지 말고 앵커·순서 반례를 병행한다. 축 부호는
  반대칭 부분·R 재구성으로 확정한다. 시각화(실습 5)는
  선택·판정 제외, scipy 비교(실습 7)와 심화·미래 참조 예고는
  해설 한정·평가 제외다.
