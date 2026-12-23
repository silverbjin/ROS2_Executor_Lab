#!/usr/bin/env python3
"""외부 테스트 프레임워크 없이 실제 함수/헤더의 정상·변이·복구를 실행.
pytest/gTest 대체 검수일 뿐 해당 프레임워크 실행 증거가 아니다.
"""
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OLD = "return v * v / (2.0 * decel)"
NEW = "return v / (2.0 * decel)"


def close(a, b):
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-6)


def python_cases(f):
    def invalid(v, a):
        try:
            f(v, a)
        except ValueError:
            return True
        return False
    cases = {
        "zero": lambda: f(0) == 0,
        "increasing": lambda: f(2) > f(1),
        "formula_v1": lambda: close(f(1), 1/3),
    }
    for i, (v, a, d) in enumerate([(0,1.5,0),(1,1.5,1/3),(2,2,1),(4,2,4)]):
        cases[f"formula_{i}"] = lambda v=v,a=a,d=d: close(f(v,a), d)
    for i, (v, a) in enumerate([(-1,1.5),(1,0),(1,-1),(math.nan,1.5),(math.inf,1.5),(1,math.nan),(1,math.inf)]):
        cases[f"invalid_{i}"] = lambda v=v,a=a: invalid(v,a)
    cases["speed_doubled"] = lambda: close(f(2), 4*f(1))
    cases["decel_doubled"] = lambda: close(f(2,2), f(2,1)/2)
    return [name for name, check in cases.items() if not check()]


def main():
    if not shutil.which("g++"):
        raise SystemExit("NOT_RUN: g++ missing")
    with tempfile.TemporaryDirectory() as work:
        tmp = Path(work)
        for label in ("baseline", "mutant", "restored"):
            source = (ROOT / "robot_utils/safety.py").read_text()
            header = (ROOT / "cpp/include/robot_utils/safety.hpp").read_text()
            mutated = label == "mutant"
            if mutated:
                assert source.count(OLD) == header.count(OLD) == 1
                source, header = source.replace(OLD, NEW), header.replace(OLD, NEW)
            ns = {}
            exec(compile(source, str(ROOT / "robot_utils/safety.py"), "exec"), ns)
            failed = python_cases(ns["compute_stop_distance"])
            expected = ["formula_2", "formula_3", "speed_doubled"] if mutated else []
            print(f"Python {label}: {16-len(failed)}/16 checks passed; failures={failed}", flush=True)
            assert failed == expected
            if mutated:
                assert not set(failed) & {"zero", "increasing", "formula_v1"}
                print("Python weak subset under mutation: 3/3 passed (missed defect)", flush=True)
            inc = tmp / "robot_utils"
            inc.mkdir(exist_ok=True)
            (inc / "safety.hpp").write_text(header)
            subprocess.run(["g++", "-std=c++17", "-Wall", "-Wextra", "-pedantic", "-I", str(tmp),
                            str(ROOT / "cpp/tests/smoke_safety.cpp"), "-o", str(tmp / "smoke")], check=True)
            result = subprocess.run([str(tmp / "smoke")], capture_output=True, text=True)
            lines = result.stdout.splitlines()
            cpp_failed = [x.removeprefix("FAIL: ") for x in lines if x.startswith("FAIL: ")]
            assert len(lines) == 8 and result.returncode == (1 if mutated else 0)
            assert cpp_failed == (["Formula", "SpeedDoubled"] if mutated else [])
            print(f"C++ {label}: {8-len(cpp_failed)}/8 checks passed; failures={cpp_failed}", flush=True)
    print("PASS: framework-free smoke, expected mutation detection, restore (NOT pytest/gtest)")


if __name__ == "__main__":
    main()
