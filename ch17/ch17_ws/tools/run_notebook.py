"""노트북 셀 순서 실행 재현(표준 라이브러리만). 매직 라인 %... 건너뜀.

사용: python3 tools/run_notebook.py [notebook.ipynb]
인자가 없으면 ../notebooks/17_vectors.ipynb를 실행한다.
셀 하나가 실패해도 나머지 셀을 계속 실행하고, 마지막에 합계를 보고한다.
"""
import json, os, sys

path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(__file__), "..", "notebooks", "17_vectors.ipynb")
nb = json.load(open(path, encoding="utf-8"))

# 노트북 위치를 작업 디렉터리로 삼아 상대 경로 import를 재현한다
ns = {"__name__": "__main__"}; cwd = os.getcwd()
os.chdir(os.path.dirname(os.path.abspath(path)))

fails = 0; ran = 0
for i, c in enumerate(nb["cells"]):
    if c["cell_type"] != "code":
        continue
    src = "".join(c.get("source", []))
    src = "\n".join(l for l in src.splitlines() if not l.lstrip().startswith("%"))
    ran += 1
    try:
        exec(compile(src, f"cell{i}", "exec"), ns)
    except Exception as e:
        fails += 1; print(f"FAIL cell{i} {e!r}")

os.chdir(cwd)
print(f"RESULT PASS={ran - fails} FAIL={fails} cells={ran}")
sys.exit(0 if fails == 0 else 1)
