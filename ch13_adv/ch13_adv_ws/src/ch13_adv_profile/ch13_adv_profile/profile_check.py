"""프로파일 설계표 검사기 (LAB-A1)."""
import argparse

from .rules import STREAMS, check_design, default_table, designed_table


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", default="designed",
                        choices=["designed", "default"])
    args, _ = parser.parse_known_args()
    table = designed_table() if args.variant == "designed" else default_table()
    for name in STREAMS:
        p = table[name]
        print(f"PROFILE {name} reliability={p['reliability']} "
              f"durability={p['durability']} depth={p['depth']} "
              f"deadline_ms={p['deadline_ms']}", flush=True)
    violations = check_design(table)
    for v in violations:
        print(f"VIOLATION {v}", flush=True)
    verdict = "PASS" if not violations else "FAIL"
    print(f"RESULT variant={args.variant} violations={len(violations)} "
          f"verdict={verdict}", flush=True)
