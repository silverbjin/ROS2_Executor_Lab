# CH23 실습 워크스페이스 (Starter)

전체 180분 실습 중심(도입 35분+실습 145분). 규약: T_AB =
"B의 점을 A로", p_A = T_AB @ p_B, 합성 T_AC = T_AB @ T_BC
(오른쪽 먼저 적용). 점 w=1, 방향 w=0(병진 미적용).

- `python3 src/check_demos.py --numpy-only`와
  `python3 tools/run_notebook.py`는 TODO 완성 전에도 PASS가 정상이다.
  시간·잔차 측정은 `--timing`으로만 RECORD 출력하며 판정하지 않는다.
- 인자 없는 check_demos와 제공 테스트 19케이스는
  `src/transform.py` TODO-1~3 완성 후 PASS에 도달하며, 미완성 시
  입력 계약 6케이스 PASS·나머지 13케이스 NotImplementedError
  실패가 정상이다.
- pytest 실행은 워크스페이스 루트에서
  `python3 -m pytest tests/ -v`로 고정한다. import 경로는 루트
  `conftest.py`가 src/를 sys.path에 추가해 고정한다.
  `tests/test_transform.py`는 판정 공개·수정 금지(19케이스),
  `tests/test_transform_student.py`는 TODO-4·5 작성 틀(skip 2개,
  skip은 PASS가 아니다).
- 노트북 `notebooks/23_transform.ipynb`는 출력 제거 Starter이다.
  TODO 셀 placeholder를 완성하고 주석 assert를 풀어 판정한다.
  시간 측정 셀은 판정 제외이며 측정 조건을 기록한다.
  `%%writefile ../src/transform.py`는 노트북이 notebooks/에 있고
  cwd가 그 폴더일 때만 성립하는 선택 절차이며, 기본 경로는
  워크스페이스 모듈 직접 완성이다. 재현 기준은 커널 재시작
  (Restart & Run All)이다.
- 판정은 ==가 아니라 allclose/isclose. inv_T 전제는 회전이 아닌
  직교이며, 속도 우위를 단정하지 않는다. 시각화(실습 10)는
  선택·판정 제외, 미래 참조 예고는 해설 한정·평가 제외다.
