"""벤더 설정 파일(XML)과 환경변수 매핑 검증 (LAB-A3). ROS 없이 실행 가능."""
import argparse
import os
import pathlib

from .rules import RMW_CONFIG_ENV, check_xml_config


def config_dir():
    try:
        from ament_index_python.packages import get_package_share_directory
        return pathlib.Path(
            get_package_share_directory("ch13_adv_network")) / "config"
    except Exception:
        return pathlib.Path(__file__).resolve().parent.parent / "config"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config-dir", default=None)
    args, _ = parser.parse_known_args()
    base = pathlib.Path(args.config_dir) if args.config_dir else config_dir()
    ok_all = True
    for name in ("fastdds_profile.xml", "cyclonedds.xml"):
        ok, detail = check_xml_config(base / name)
        ok_all = ok_all and ok
        print(f"CONFIG_{'OK' if ok else 'FAIL'} file={name} root={detail}",
              flush=True)
    for rmw, env in RMW_CONFIG_ENV.items():
        print(f"RMW_ENV rmw={rmw} env={env} "
              f"value={os.environ.get(env, '(unset)')}", flush=True)
    print(f"RESULT config_ok={str(ok_all).lower()} "
          f"verdict={'PASS' if ok_all else 'FAIL'}", flush=True)
