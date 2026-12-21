"""fault injection(LAB-A5): 예외(처리) 또는 프로세스 종료(미처리)를 주입한다."""
import os

import rclpy
from rclpy.executors import ExternalShutdownException
from geometry_msgs.msg import Twist
from rclpy.node import Node
from std_msgs.msg import String


class FaultInjector(Node):
    def __init__(self):
        super().__init__("fault_injector")
        self.declare_parameter("mode", "none")  # none | exception | exit
        self.declare_parameter("trigger_after", 2.0)
        self.mode = str(self.get_parameter("mode").value)
        trigger = float(self.get_parameter("trigger_after").value)
        self.heartbeat_pub = self.create_publisher(String, "heartbeat", 10)
        self.cmd_pub = self.create_publisher(Twist, "cmd_synth", 10)
        self.count = 0
        self.faulted = False
        self.create_timer(0.1, self.tick)
        if self.mode != "none":
            self.create_timer(trigger, self.inject)
        print(f"READY fault_injector mode={self.mode}", flush=True)

    def tick(self):
        self.count += 1
        hb = String()
        hb.data = f"heartbeat={self.count}"
        self.heartbeat_pub.publish(hb)
        if not self.faulted:
            cmd = Twist()
            cmd.linear.x = 0.5
            self.cmd_pub.publish(cmd)

    def inject(self):
        if self.faulted:
            return
        self.faulted = True
        if self.mode == "exit":
            print("FAULT exit injected", flush=True)
            os._exit(1)
        # exception 모드: 콜백 예외를 잡아 안전 정지 명령을 내고 생존한다.
        try:
            raise RuntimeError("injected callback fault")
        except RuntimeError as exc:
            self.get_logger().error(f"callback fault handled: {exc}")
            stop = Twist()
            stop.linear.x = 0.0
            self.cmd_pub.publish(stop)
            print("FAULT exception handled stop_cmd=0.0", flush=True)


def main():
    rclpy.init()
    node = FaultInjector()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        print("DONE fault_injector", flush=True)
        try:
            node.destroy_node()
        except Exception:
            pass
        try:
            rclpy.shutdown()
        except Exception:
            pass


if __name__ == "__main__":
    main()
