"""Discovery Server·도메인·네임스페이스 설정 검증 (LAB-A4/A5)."""
import argparse

from .rules import check_config, discovery_env


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--server", default="127.0.0.1:11811")
    parser.add_argument("--domain", type=int, default=53)
    parser.add_argument("--namespace", default="/robot1")
    args, _ = parser.parse_known_args()
    violations = check_config(args.server, args.domain, args.namespace)
    for v in violations:
        print(f"VIOLATION {v}", flush=True)
    for key, value in discovery_env(args.server).items():
        print(f"ENV {key}={value}", flush=True)
    verdict = "PASS" if not violations else "FAIL"
    print(f"RESULT server={args.server} domain={args.domain} "
          f"namespace={args.namespace} violations={len(violations)} "
          f"verdict={verdict}", flush=True)
