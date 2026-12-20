"""빌드 시간 측정: 선택 빌드 vs 전체 재빌드 (LAB-A6)."""
import argparse, pathlib, subprocess, sys, time
from ch15_adv_ops.rules import build_metrics

def timed(cmd, cwd):
    start = time.monotonic()
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return time.monotonic() - start, r.returncode

def main(args=None):
    p = argparse.ArgumentParser()
    p.add_argument("--ws", default=".")
    p.add_argument("--package", default="ch15_adv_ops")
    a = p.parse_args(args)
    ws = pathlib.Path(a.ws).resolve()
    select_sec, rc1 = timed(["colcon", "build", "--symlink-install",
                             "--packages-select", a.package], ws)
    all_sec, rc2 = timed(["colcon", "build", "--symlink-install"], ws)
    artifacts = [ws / "install/ch15_adv_ops/lib/ch15_adv_ops/smoke_check",
                 ws / "install/ch15_adv_perf/lib/ch15_adv_perf/perf_pub_node",
                 ws / "install/ch15_adv_lifecycle/lib/ch15_adv_lifecycle/lifecycle_manager"]
    artifacts_ok = all(x.exists() for x in artifacts)
    m = build_metrics(select_sec, all_sec)
    ok = rc1 == 0 and rc2 == 0 and artifacts_ok and m["select_faster"]
    print(f"RESULT build select_sec={select_sec:.2f} all_sec={all_sec:.2f} "
          f"speedup={m['speedup']:.2f} artifacts_ok={str(artifacts_ok).lower()} "
          f"verdict={'PASS' if ok else 'FAIL'}", flush=True)
    return 0 if ok else 2

if __name__ == "__main__":
    sys.exit(main())
