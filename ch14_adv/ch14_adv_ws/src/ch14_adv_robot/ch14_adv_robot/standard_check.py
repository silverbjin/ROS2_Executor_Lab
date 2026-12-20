"""LAB-A1: URDF가 REP-105/103 최소 규칙을 지키는지 점검한다.

사용법: ros2 run ch14_adv_robot standard_check [--urdf 파일명|경로]
위반이 없으면 RESULT violations=0 verdict=PASS, 있으면 위반 코드를
한 줄씩 VIOLATION으로 지목하고 verdict=FAIL을 출력한다.
"""
import argparse
import pathlib

from .rules import check_urdf_text


def resolve_urdf(name):
    path = pathlib.Path(name)
    if path.exists():
        return path
    try:
        from ament_index_python.packages import get_package_share_directory
        candidate = pathlib.Path(
            get_package_share_directory("ch14_adv_robot")) / "urdf" / name
        if candidate.exists():
            return candidate
    except Exception:
        pass
    candidate = pathlib.Path(__file__).resolve().parent.parent / "urdf" / name
    return candidate


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--urdf", default="adv_robot.urdf")
    args = parser.parse_args()
    path = resolve_urdf(args.urdf)
    violations = check_urdf_text(path.read_text())
    for violation in violations:
        print(f"VIOLATION {violation}", flush=True)
    verdict = "PASS" if not violations else "FAIL"
    print(f"RESULT urdf={path.name} violations={len(violations)} "
          f"verdict={verdict}", flush=True)


if __name__ == "__main__":
    main()
