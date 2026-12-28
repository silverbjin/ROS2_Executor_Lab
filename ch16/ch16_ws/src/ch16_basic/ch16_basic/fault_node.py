"""D-04 callback exception and safety stop demo.

Publishes a synthetic velocity command (cmd_synth, never connected to
real equipment, capped at 0.5 m/s) and injects an exception after
fault_after_sec. With handle_exception=true the exception is caught
narrowly, a stop command (0) is published first, then an ERROR log is
left (REQ-13/14). With false the exception propagates so students can
observe the actual executor behaviour (E-04/F-04).
TODO-2 (student): reimplement the handled path in student_exercise.py.
"""
# 힌트(TODO-2): 예외가 났을 때 안전 동작과 기록 중 무엇이 먼저여야 하는지, 그리고 예외를 어디까지 좁게 잡아야 콜백 밖으로 번지지 않는지 순서로 생각하라.
# 관련 슬라이드: 본편 S-17 「콜백 예외는 어디까지 번질까요?」, S-32 「재생 무수신과 노드 사망 — 조건을 나눠 봅니다」
import os
import sys
import time

import rclpy
from rclpy.executors import ExternalShutdownException
from geometry_msgs.msg import Twist
from rclpy.node import Node


class FaultNode(Node):
    def __init__(self):
        super().__init__("fault_node")
        self.declare_parameter("handle_exception", True)
        self.declare_parameter("fault_after_sec", 2.0)
        self.declare_parameter("speed", 0.3)
        self.handle_fault = bool(self.get_parameter("handle_exception").value)
        self.fault_after = float(self.get_parameter("fault_after_sec").value)
        self.speed = min(float(self.get_parameter("speed").value), 0.5)
        self.pub = self.create_publisher(Twist, "cmd_synth", 10)
        self.started = time.monotonic()
        self.fault_done = False
        self.timer = self.create_timer(0.2, self.on_timer)
        print(
            f"READY node=fault_node handle_exception={self.handle_fault}",
            flush=True,
        )

    def publish_cmd(self, speed):
        msg = Twist()
        msg.linear.x = speed
        self.pub.publish(msg)

    def inject_fault(self):
        raise RuntimeError("synthetic callback fault")

    def on_timer(self):
        elapsed = time.monotonic() - self.started
        self.get_logger().debug(f"tick elapsed={elapsed:.1f}")
        if not self.fault_done and elapsed >= self.fault_after:
            self.fault_done = True
            print(f"FAULT_INJECTED handle={self.handle_fault}", flush=True)
            if self.handle_fault:
                try:
                    self.inject_fault()
                except RuntimeError as exc:
                    self.publish_cmd(0.0)
                    self.get_logger().error(
                        f"FAULT handled: stop command published ({exc})"
                    )
                    print("FAULT_HANDLED stop=0.0", flush=True)
                return
            self.inject_fault()
        if self.fault_done:
            self.publish_cmd(0.0)
        else:
            self.publish_cmd(self.speed)


def main():
    rclpy.init()
    node = FaultNode()
    try:
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.1)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    except RuntimeError as exc:
        print(f"FAULT_UNHANDLED error={exc}", flush=True)
        sys.stdout.flush()
        os._exit(1)
    finally:
        print("DONE node=fault_node", flush=True)
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
