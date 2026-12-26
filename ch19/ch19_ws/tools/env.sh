#!/bin/sh
python3 --version
python3 -c "import numpy;print('numpy',numpy.__version__)"
python3 -m pytest --version || echo 'pytest 부재: python3-pytest 설치 필요(필수 판정 도구)'
echo 'Jupyter/Matplotlib은 선택 경로(NOT_RUN), 필수 판정은 스크립트+셀 러너+pytest'
