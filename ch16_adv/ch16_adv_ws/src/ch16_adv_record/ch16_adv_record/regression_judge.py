"""재생 회귀 판정(LAB-A2): 수신 건수가 기준 미만이면 FAIL로 종료 코드 1."""
import argparse
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--received", type=int, required=True)
    parser.add_argument("--min-count", type=int, default=10)
    args = parser.parse_args()
    ok = args.received >= args.min_count
    print(f"REGRESSION {'PASS' if ok else 'FAIL'} "
          f"received={args.received} min={args.min_count}", flush=True)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
