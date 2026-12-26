# CH17 통합 실습 워크스페이스 (Starter)

통합 1(CH17+CH21) 360분(강의 150+실습 210) 중 실습 210분용.
`python3 src/check_demos.py --numpy-only`와 `python3 tools/run_notebook.py`는
TODO 완성 전에도 PASS가 정상이다. 인자 없는 check_demos와 단위 테스트 TODO
항목은 `src/vectors.py` TODO-1~6 완성 후 PASS에 도달하며 미완성 시 FAIL이
정상이다. 노트북 `notebooks/17_vectors.ipynb`는 출력 제거 Starter이며 TODO 셀
placeholder를 완성하고 주석 assert를 풀어 판정한다. 판정은 ==가 아니라
allclose/isclose, 퇴화 입력은 NaN이 아니라 ValueError다. pytest는 통합 2에서
도입하므로 이 챕터 판정은 check_demos+노트북 셀 러너+unittest로 한다.
