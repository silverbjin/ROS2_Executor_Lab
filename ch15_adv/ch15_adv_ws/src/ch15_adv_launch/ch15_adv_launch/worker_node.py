"""파라미터·heartbeat·크래시 주입을 갖춘 작업 노드."""
import os
import rclpy
from rclpy.node import Node
from rcl_interfaces.msg import SetParametersResult
from std_msgs.msg import String
from ch15_adv_launch.rules import validate_gain

class Worker(Node):
    def __init__(self):
        super().__init__("worker")
        self.declare_parameter("gain", 1.0)
        self.declare_parameter("period_sec", 0.5)
        self.declare_parameter("crash_after_sec", 0.0)
        self.add_on_set_parameters_callback(self.on_set)
        self.pub = self.create_publisher(String, "heartbeat", 10)
        period = float(self.get_parameter("period_sec").value)
        self.timer = self.create_timer(period, self.tick)
        crash = float(self.get_parameter("crash_after_sec").value)
        if crash > 0:
            self.crash_timer = self.create_timer(crash, self.crash)
        self.count = 0
        print(f"READY node={self.get_fully_qualified_name()} "
              f"gain={float(self.get_parameter('gain').value)} "
              f"period_sec={period}", flush=True)
    def on_set(self, params):
        for p in params:
            if p.name == "gain":
                ok, reason = validate_gain(p.value)
                print(f"PARAM_SET name=gain value={p.value} "
                      f"accepted={str(ok).lower()} reason={reason}", flush=True)
                if not ok:
                    return SetParametersResult(successful=False, reason=reason)
            if p.name == "period_sec" and float(p.value) <= 0:
                print("PARAM_SET name=period_sec accepted=false "
                      "reason=period must be positive", flush=True)
                return SetParametersResult(successful=False,
                                           reason="period must be positive")
        return SetParametersResult(successful=True)
    def tick(self):
        self.count += 1
        msg = String()
        msg.data = f"{self.get_fully_qualified_name()} {self.count}"
        self.pub.publish(msg)
    def crash(self):
        print(f"PROCESS_EXIT node={self.get_fully_qualified_name()} "
              "reason=injected_crash", flush=True)
        os._exit(3)

def main(args=None):
    rclpy.init(args=args)
    node = Worker()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == "__main__":
    main()
