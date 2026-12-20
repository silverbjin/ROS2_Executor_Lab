"""런타임 의존성 점검: package.xml 선언 대 실제 설치 대조 (LAB-A7).

deb 생성·Docker 이미지 빌드는 CI 컨테이너 제약으로 HOLD이며,
여기서는 의존성 목록 보고와 누락 검출까지만 수행한다.
"""
import argparse, pathlib, sys
import xml.etree.ElementTree as ET

def main(args=None):
    p = argparse.ArgumentParser()
    p.add_argument("--ws", default=".")
    a = p.parse_args(args)
    try:
        from ament_index_python.packages import get_package_prefix
    except ImportError:
        get_package_prefix = None
    declared = {}
    for xml_path in sorted(pathlib.Path(a.ws).glob("src/*/package.xml")):
        root = ET.parse(xml_path).getroot()
        pkg = root.findtext("name")
        deps = [e.text for tag in ("depend", "exec_depend", "build_depend",
                                   "buildtool_depend")
                for e in root.findall(tag) if e.text]
        declared[pkg] = deps
    all_deps = sorted({d for deps in declared.values() for d in deps})
    missing = []
    for dep in all_deps:
        if dep in declared or dep.startswith("ament_"):
            continue
        if get_package_prefix is None:
            missing.append(dep); continue
        try:
            get_package_prefix(dep)
        except Exception:
            missing.append(dep)
    print(f"DEPS packages={sorted(declared)} declared={all_deps} "
          f"missing={missing} verdict={'PASS' if not missing else 'FAIL'}",
          flush=True)
    print("PACKAGING deb=hold docker=hold reason=ci_container_constraint "
          "scope=dependency_check_only", flush=True)
    return 0 if not missing else 2

if __name__ == "__main__":
    sys.exit(main())
