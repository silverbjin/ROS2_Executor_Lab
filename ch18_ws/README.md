# CH18 통합 실습 워크스페이스 (Starter)

통합 2 = CH18 이론 + CH22 실습. 전체 360분(강의 150분+실습 210분).
규약: 능동 열벡터 R @ p, 오른손 규칙, 합성은 오른쪽 먼저 적용,
오일러 ZYX(euler_zyx(yaw, pitch, roll) = Rz @ Ry @ Rx). 각도는 라디안.
손 계산 먼저, NumPy 검산은 그 다음이다.

- `python3 src/check_demos.py --numpy-only`와
  `python3 tools/run_notebook.py`는 TODO 완성 전에도 PASS가 정상이다.
- 인자 없는 check_demos와 제공 테스트 48케이스는 `src/rotation.py`
  TODO-1~3 완성 후 PASS에 도달하며, 미완성 시 제공 테스트 48건이
  전부 NotImplementedError로 실패하는 것이 정상이다.
- pytest 실행은 워크스페이스 루트에서
  `python3 -m pytest tests/ -v`로 고정한다. import 경로는 루트
  `conftest.py`가 src/를 sys.path에 추가해 고정한다.
  `tests/test_rotation.py`는 판정 공개·수정 금지(48케이스:
  앵커 4·축 보존 6·직교 12·det 12·역회전 12·순서 반례 1·euler 1),
  `tests/test_rotation_student.py`는 TODO-4·5 작성 틀(skip 2개,
  skip은 PASS가 아니다). 성질 테스트만으로는 부호 반전·전치 구현을
  잡지 못하므로 앵커·축 보존·순서 반례를 병행한다.
- 노트북 `notebooks/18_rotation.ipynb`는 출력 제거 Starter이다.
  TODO 셀 placeholder를 완성하고 주석 assert를 풀어 판정한다.
  `%%writefile ../src/rotation.py`는 노트북이 notebooks/에 있고
  cwd가 그 폴더일 때만 성립하는 선택 절차이며, 기본 경로는
  워크스페이스 모듈 직접 완성이다.
- `src/vectors.py`는 통합 1 완성본 동봉분(skew 재사용)이다.
- 판정은 ==가 아니라 allclose/isclose, 재직교화 임계값은 오차
  노름 1e-12. det 단독·직교 단독으로 SO(3)를 판정하지 않는다.
  스칼라 각도 계약(배열·NaN·inf는 ValueError, 비수치는 TypeError),
  Gram-Schmidt 퇴화·로드리게스 영축은 ValueError이다.
- scipy는 해설 한정(부재 시 skip, 평가 제외), 3D 시각화는
  선택·판정 제외, 로드리게스 TODO-7은 선택이다.
- 연습문제 본문 30문항+자율학습 부록은 M3에서 제작한다.
