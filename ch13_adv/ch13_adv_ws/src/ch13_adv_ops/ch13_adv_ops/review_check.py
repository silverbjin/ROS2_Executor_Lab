"""토픽 설계 리뷰 검사기 (LAB-A8)."""
import argparse

from .rules import fixed_table, review, risky_table


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", default="risky",
                        choices=["risky", "fixed"])
    args, _ = parser.parse_known_args()
    table = risky_table() if args.variant == "risky" else fixed_table()
    for t in table:
        print(f"TOPIC {t['name']} pub={t['pub_reliability']} "
              f"sub={t['sub_reliability']} history={t['history']} "
              f"depth={t['depth']} deadline_ms={t['deadline_ms']} "
              f"durability={t['durability']}", flush=True)
    violations = review(table)
    for v in violations:
        print(f"VIOLATION {v}", flush=True)
    verdict = "PASS" if not violations else "FAIL"
    print(f"RESULT variant={args.variant} violations={len(violations)} "
          f"verdict={verdict}", flush=True)
