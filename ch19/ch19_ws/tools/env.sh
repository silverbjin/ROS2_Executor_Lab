#!/usr/bin/env bash
# 환경 확인: Native Ubuntu 24.04, Python 3.12, NumPy 1.26 이상 (apt python3-numpy)
python3 -c "import sys; print('Python', sys.version.split()[0])"
python3 -c "import numpy; print('NumPy', numpy.__version__)" || echo "NumPy 없음: sudo apt install python3-numpy"
