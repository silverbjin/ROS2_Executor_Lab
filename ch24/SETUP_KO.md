# CH24 환경 준비 R01
- Native Ubuntu 24.04, Python 3.12, NumPy 1.26 이상, pytest
  (apt `python3-pytest`) 기준. pytest는 필수 판정 도구입니다.
  Jupyter·scipy·Matplotlib은 선택·해설 경로이며 학생 PC 재현은
  NOT_RUN입니다. Jupyter가 없으면 .py 실행+pytest와
  tools/run_notebook.py 셀 러너로 같은 판정을 수행합니다.
- 확인: `python3 -c "import numpy; print(numpy.__version__)"`,
  `python3 -m pytest --version`
- 워크스페이스: CH24_Lab_WS.zip 압축 해제 후 `bash tools/env.sh`,
  TODO 완성 후 워크스페이스 루트에서 `bash tools/check.sh`와
  `python3 -m pytest tests/ -v`
- 왕복 오차 측정은 환경·스케일 의존이라 측정 조건(점 수·스케일·
  시드·버전)을 함께 기록합니다. 느린 PC에서는 점군 크기 축소
  경로를 씁니다.
