#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/.."
python3 -c "import sys, numpy; print('Python', sys.version.split()[0]); print('NumPy', numpy.__version__)"
python3 -m unittest discover -s test -v
python3 src/check_demos.py
