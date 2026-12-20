"""합성/분리 측정 로그 두 개를 방향·비율로 판정한다 (LAB-A3)."""
import argparse, pathlib, re, sys
from ch15_adv_ops.rules import perf_verdict

def parse(path):
    m = re.search(r"RESULT perf received=(\d+) mean_latency_ms=([0-9.]+) "
                  r"p95_latency_ms=([0-9.]+).*throughput_msg_sec=([0-9.]+)",
                  pathlib.Path(path).read_text(errors="replace"))
    if not m:
        return None
    return {"received": int(m.group(1)), "mean": float(m.group(2)),
            "p95": float(m.group(3)), "tput": float(m.group(4))}

def main(args=None):
    p = argparse.ArgumentParser()
    p.add_argument("--separate", required=True)
    p.add_argument("--composed", required=True)
    p.add_argument("--expected", type=int, required=True)
    p.add_argument("--label", default="large")
    a = p.parse_args(args)
    sep, comp = parse(a.separate), parse(a.composed)
    if sep is None or comp is None:
        print(f"PERF label={a.label} verdict=FAIL reason=missing_result "
              f"separate={sep} composed={comp}", flush=True)
        return 2
    verdict, ratio = perf_verdict(sep["mean"], comp["mean"],
                                  min(sep["received"], comp["received"]),
                                  a.expected)
    print(f"PERF label={a.label} verdict={verdict} ratio={ratio:.3f} "
          f"separate_mean_ms={sep['mean']} composed_mean_ms={comp['mean']} "
          f"separate_p95_ms={sep['p95']} composed_p95_ms={comp['p95']} "
          f"separate_tput={sep['tput']} composed_tput={comp['tput']} "
          f"received_separate={sep['received']} "
          f"received_composed={comp['received']}", flush=True)
    return 0 if verdict in ("PASS", "PASS_WEAK") else 2

if __name__ == "__main__":
    sys.exit(main())
