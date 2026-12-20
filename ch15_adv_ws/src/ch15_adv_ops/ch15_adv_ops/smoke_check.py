"""기동 스모크 검사: 기대 노드 집합이 실제로 떴는지 판정 (LAB-A7)."""
import argparse, sys, time
import rclpy
from rclpy.node import Node
from ch15_adv_ops.rules import smoke_verdict

def main(args=None):
    p = argparse.ArgumentParser()
    p.add_argument("--expect", required=True, help="쉼표 구분 노드 이름")
    p.add_argument("--timeout", type=float, default=10.0)
    a, ros_args = p.parse_known_args(args)
    expected = [n.strip().lstrip("/") for n in a.expect.split(",") if n.strip()]
    rclpy.init(args=ros_args)
    node = Node("smoke_check")
    present, end = set(), time.monotonic() + a.timeout
    try:
        while time.monotonic() < end:
            rclpy.spin_once(node, timeout_sec=0.3)
            present = {name for name, _ns in
                       node.get_node_names_and_namespaces()}
            if all(n in present for n in expected):
                break
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass
    verdict, missing = smoke_verdict(expected, present)
    print(f"SMOKE verdict={verdict} expected={expected} "
          f"present={sorted(present)} missing={missing}", flush=True)
    node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()
    return 0 if verdict == "PASS" else 2

if __name__ == "__main__":
    sys.exit(main())
