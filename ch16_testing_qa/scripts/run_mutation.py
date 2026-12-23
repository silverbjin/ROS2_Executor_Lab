#!/usr/bin/env python3
"""LAB 03/04: 임시 복사본에서만 변이 실험. 기대 실패의 원인까지 검사."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OLD = "return v * v / (2.0 * decel)"
NEW = "return v / (2.0 * decel)"


def run(args, cwd, expected=0):
    print("+", " ".join(map(str, args)), flush=True)
    result = subprocess.run(args, cwd=cwd, check=False)
    if result.returncode != expected:
        raise RuntimeError(f"expected rc={expected}, got {result.returncode}")


def check_xml(path, count, expected_failures, *, prefixes=False):
    tree = ET.parse(path)
    cases = tree.findall(".//testcase")
    failed = [c.get("name", "") for c in cases if c.find("failure") is not None]
    errors = [c for c in cases if c.find("error") is not None or c.find("skipped") is not None]
    if len(cases) != count or errors or len(failed) != len(expected_failures):
        raise RuntimeError(f"Unexpected test outcomes: total={len(cases)}, failed={failed}")
    for name in expected_failures:
        if not any(x.startswith(name) if prefixes else x == name for x in failed):
            raise RuntimeError(f"Expected detection missing: {name}; found {failed}")
    print("Verified test counts and intended failures:", failed, flush=True)


def mutate(path):
    text = path.read_text()
    if text.count(OLD) != 1:
        raise RuntimeError("Canonical formula not found exactly once")
    path.write_text(text.replace(OLD, NEW))


def python_lab(tmp):
    shutil.copytree(ROOT / "robot_utils", tmp / "robot_utils", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(ROOT / "tests", tmp / "tests", ignore=shutil.ignore_patterns("__pycache__"))
    target = tmp / "robot_utils/safety.py"
    args = [sys.executable, "-m", "pytest", "tests/test_safety.py", "-v"]
    run(args + ["--junitxml=baseline.xml"], tmp)
    check_xml(tmp / "baseline.xml", 16, [])
    mutate(target)
    run(args + ["-k", "test_stop_distance", "--junitxml=weak.xml"], tmp)
    check_xml(tmp / "weak.xml", 3, [])
    run(args + ["--junitxml=mutant.xml"], tmp, expected=1)
    check_xml(tmp / "mutant.xml", 16, [
        "test_formula_cases[2.0-2.0-1.0]", "test_formula_cases[4.0-2.0-4.0]", "test_speed_doubled"])
    shutil.copyfile(ROOT / "robot_utils/safety.py", target)
    # 바이트코드 캐시 제거: 같은 초 안에 수정된 파일도 확실히 재로딩한다.
    shutil.rmtree(tmp / "robot_utils/__pycache__", ignore_errors=True)
    run(args + ["--junitxml=restored.xml"], tmp)
    check_xml(tmp / "restored.xml", 16, [])
    return ["baseline.xml", "weak.xml", "mutant.xml", "restored.xml"]


def cpp_lab(tmp):
    shutil.copytree(ROOT / "cpp", tmp / "cpp", ignore=shutil.ignore_patterns("build"))
    target = tmp / "cpp/include/robot_utils/safety.hpp"
    run(["cmake", "-S", "cpp", "-B", "build"], tmp)
    def build_test(name, expected, failures):
        run(["cmake", "--build", "build", "-j2"], tmp)
        run(["ctest", "--test-dir", "build", "--output-on-failure",
             "--no-tests=error", "--output-junit", str(tmp / name)], tmp, expected)
        check_xml(tmp / name, 8, failures)
    build_test("baseline.xml", 0, [])
    mutate(target)
    build_test("mutant.xml", 8, ["SafetyTest.Formula", "SafetyTest.SpeedDoubled"])
    shutil.copyfile(ROOT / "cpp/include/robot_utils/safety.hpp", target)
    build_test("restored.xml", 0, [])
    return ["baseline.xml", "mutant.xml", "restored.xml"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["python", "cpp"])
    args = parser.parse_args()
    out = ROOT / "runs" / ("mutation_" + args.mode)
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ch16-mutation-") as path:
        tmp = Path(path)
        try:
            (python_lab if args.mode == "python" else cpp_lab)(tmp)
        finally:
            for report in tmp.glob("*.xml"):
                shutil.copyfile(report, out / report.name)
    print("PASS: baseline → intended mutation result → restored; original source untouched")


if __name__ == "__main__":
    main()
