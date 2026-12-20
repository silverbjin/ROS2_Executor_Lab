"""기동 장애 진단 리포트: 로그에서 원인 후보를 지목한다 (LAB-A8)."""
import argparse, pathlib, sys
from ch15_adv_ops.rules import diagnose

NEXT_STEP = {
    "PARAM_REJECTED": "파라미터 값 범위와 YAML 층을 확인하라",
    "TRANSITION_FAILURE": "실패 노드의 configure 조건과 기동 순서를 확인하라",
    "PROCESS_EXIT": "종료 사유와 respawn/watchdog 정책을 확인하라",
    "NODE_MISSING": "launch 구성 조건과 네임스페이스를 확인하라",
    "HEALTHY": "정상 기동 증거를 기록하라",
    "UNKNOWN": "ros2 doctor와 노드 상태부터 확인하라",
}

def main(args=None):
    p = argparse.ArgumentParser()
    p.add_argument("--log", required=True)
    a = p.parse_args(args)
    text = pathlib.Path(a.log).read_text(errors="replace")
    cause = diagnose(text)
    print(f"DIAGNOSIS cause={cause} next_step={NEXT_STEP[cause]}", flush=True)
    return 0

if __name__ == "__main__":
    sys.exit(main())
