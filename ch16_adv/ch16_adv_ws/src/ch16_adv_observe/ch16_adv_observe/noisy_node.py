"""로그 정책(LAB-A4): throttle 유무에 따른 정보 로그량 비교 + ERROR 누락 확인."""
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


class NoisyNode(Node):
    def __init__(self):
        super().__init__("noisy_node")
        self.declare_parameter("throttle_sec", 0.0)
        self.throttle = float(self.get_parameter("throttle_sec").value)
        self.count = 0
        self.create_timer(0.05, self.tick)
        self.get_logger().error("injected error event")
        print("READY noisy_node", flush=True)

    def tick(self):
        self.count += 1
        if self.throttle > 0:
            self.get_logger().info(f"tick {self.count}",
                                   throttle_duration_sec=self.throttle)
        else:
            self.get_logger().info(f"tick {self.count}")


def main():
    rclpy.init()
    node = NoisyNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        print(f"DONE noisy_node count={node.count}", flush=True)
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
