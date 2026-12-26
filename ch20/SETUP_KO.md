# CH20 통합 환경 준비 R01
- Native Ubuntu 24.04, Python 3.12, NumPy 1.26 이상, pytest (apt 기준).
  Jupyter·scipy는 선택 경로이며 학생 PC 재현은 NOT_RUN이다.
  Jupyter가 없으면 .py 실행과 tools/run_notebook.py 셀 러너로
  같은 판정을 수행한다. scipy 결과는 평가 대상이 아니다.
- 확인: `python3 -c "import numpy, pytest; print(numpy.__version__, pytest.__version__)"`
- 워크스페이스: CH20_Lab_WS_V2.zip 압축 해제 후 `bash tools/env.sh`,
  TODO 완성 후 `bash tools/check.sh`, pytest는 루트에서 실행
