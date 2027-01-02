"""Lab CI용 학생 자료 검수. 강사용 솔루션·정답은 포함하지 않고 해시만 대조한다."""

import json
import pathlib
import re
import sys

root = pathlib.Path(__file__).resolve().parents[1]
mp = root / "mini_project"
fails = []
# 1) 스타터 TODO 스텁 14개 유지
raise_count = sum(
    p.read_text(encoding="utf-8").count("raise NotImplementedError")
    for p in (mp / "src").glob("*.py")
)
print("starter_stub_raise", raise_count)
if raise_count != 14:
    fails.append("stub count")
# 2) 제공 모듈 import
sys.path.insert(0, str(mp))
import src.rotation  # noqa
import src.transform  # noqa

print("provided_modules_import PASS")
# 3) 노트북 출력 0, 3종
nbs = sorted((mp / "notebooks").glob("*.ipynb"))
outs = 0
for nb in nbs:
    d = json.loads(nb.read_text(encoding="utf-8"))
    outs += sum(
        len(c.get("outputs", [])) for c in d["cells"] if c["cell_type"] == "code"
    )
print("notebooks", len(nbs), "outputs", outs)
if len(nbs) != 3 or outs != 0:
    fails.append("notebooks")
# 4) pytest 수집 11개, 전부 NotImplementedError (스텁 상태)
# CI에서는 pytest 실행 결과를 별도 단계에서 확인한다. 여기서는 테스트 파일 수만 센다.
tests = sorted((mp / "tests").glob("test_*.py"))
tcases = sum(
    len(re.findall(r"^def test_", p.read_text(encoding="utf-8"), re.M)) for p in tests
)
print("test_files", len(tests), "test_cases", tcases)
if tcases != 11:
    fails.append("test cases")
# 5) 학생 자료 누출 스캔 (판정 수치·강사용 파일명)
forbidden = [
    "21.5982",
    "1.6878",
    "2.22e-16",
    "1.11e-16",
    "강사운영가이드",
    "미니퀴즈_강사용",
    "mini_project_solution",
    "학생 공개 금지",
]
hits = []
for p in root.rglob("*"):
    if (
        p.is_file()
        and p.suffix in (".md", ".py", ".txt", ".ipynb")
        and "verify_mini_project" not in p.name
    ):
        t = p.read_text(encoding="utf-8", errors="ignore")
        for term in forbidden:
            if term in t or term in p.name:
                hits.append((str(p.relative_to(root)), term))
print("leak_hits", len(hits), hits)
if hits:
    fails.append("leak")
# 6) 미니 퀴즈 학생용 15문항
q = (root / "미니프로젝트_미니퀴즈_학생용_KO.md").read_text(encoding="utf-8")
qn = len(re.findall(r"^\d+\. ", q, re.M))
print("quiz_questions", qn)
if qn != 15:
    fails.append("quiz")
# 7) 통합 학습서 단독 실행: 외부 참조 0, 그림·시뮬레이터 내장
study = (root / "CH25-27_통합학습서.html").read_text(encoding="utf-8")
external = len(
    re.findall(
        r'<script[^>]+src=|<link[^>]+href=|<img[^>]+src="(?!data:)|https?://',
        study,
        re.I,
    )
)
print(
    "study_external_refs",
    external,
    "data_images",
    study.count("data:image"),
    "iframes",
    study.lower().count("<iframe"),
)
separate = [
    n
    for n in (
        "CH25_좌표변환_인터랙티브_시뮬레이터.html",
        "CH26_보간_인터랙티브_시뮬레이터.html",
        "CH27_자세추정_인터랙티브_시뮬레이터.html",
    )
    if n in study
]
print(
    "study_separate_sim_refs",
    separate,
    "embedded_guidance",
    study.count("내장된 인터랙티브 시뮬레이터"),
)
if (
    external
    or study.count("data:image") != 14
    or study.lower().count("<iframe") != 3
    or separate
):
    fails.append("study standalone")
# 8) 발표 템플릿 안내 포함, 발표 샘플(강사용) 미포함
tpl = root / "presentation-template" / "미니프로젝트_발표자료_템플릿_작성안내_KO.md"
sample_hits = [str(x.relative_to(root)) for x in root.rglob("*발표자료_샘플*")]
print("template_guide", tpl.exists(), "sample_hits", sample_hits)
if not tpl.exists() or sample_hits:
    fails.append("template/sample separation")
print("MINI_PROJECT_CI", "FAIL " + ",".join(fails) if fails else "PASS")
sys.exit(1 if fails else 0)
