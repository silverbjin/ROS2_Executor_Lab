"""강의 공개 예제 판정값 미리보기."""
import subprocess, sys, os
sys.exit(subprocess.call([sys.executable, "src/check_demos.py", "--numpy-only"],
                         cwd=os.path.join(os.path.dirname(__file__), "..")))
