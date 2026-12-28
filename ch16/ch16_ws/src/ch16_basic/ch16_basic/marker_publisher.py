"""D-02 Marker publisher.

TODO-1 (student): the default scale is 0.0, so the marker is invisible
in RViz2 (failure F-02). Fix the defaults so the marker is visible:
frame_id "map", scale > 0, alpha > 0, a sensible lifetime.
Parameters exist so each display condition can be injected one at a
time for experiment E-02.
"""
# 힌트(TODO-1): 화면 표시 문제와 발행 문제를 먼저 분리하라. 토픽으로 나가는 필드를 직접 확인하고, 표시 조건을 한 번에 하나씩만 바꿔 어느 기본값이 표시를 막는지 좁혀 가라.
# 관련 슬라이드: 본편 S-14 「Marker 발행 — 계산 결과를 토픽으로 내보냅니다」, S-15 「마커가 안 보이는 조건 다섯 가지」, S-31 「마커가 안 보일 때 — 조건 순서로 좁힙니다」
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from visualization_msgs.msg import Marker


class MarkerPublisher(Node):
    def __init__(self):
        super().__init__("marker_publisher")
        self.declare_parameter("frame_id", "map")
        self.declare_parameter("scale", 0.0)  # TODO-1: invisible default
        self.declare_parameter("alpha", 1.0)
        self.declare_parameter("lifetime_sec", 0.0)
        self.declare_parameter("reliability", "reliable")
        self.declare_parameter("rate_hz", 2.0)
        reliability = str(self.get_parameter("reliability").value)
        qos = QoSProfile(
            depth=10,
            reliability=(
                ReliabilityPolicy.BEST_EFFORT
                if reliability == "best_effort"
                else ReliabilityPolicy.RELIABLE
            ),
        )
        self.pub = self.create_publisher(Marker, "obstacle_marker", qos)
        rate = float(self.get_parameter("rate_hz").value)
        self.timer = self.create_timer(1.0 / rate, self.on_timer)
        print("READY node=marker_publisher", flush=True)

    def on_timer(self):
        frame_id = str(self.get_parameter("frame_id").value)
        scale = float(self.get_parameter("scale").value)
        alpha = float(self.get_parameter("alpha").value)
        lifetime = float(self.get_parameter("lifetime_sec").value)
        marker = Marker()
        marker.header.frame_id = frame_id
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.ns = "obstacle"
        marker.id = 1
        marker.type = Marker.CUBE
        marker.action = Marker.ADD
        marker.pose.position.x = 2.3
        marker.pose.position.y = 0.0
        marker.pose.position.z = 0.5
        marker.pose.orientation.w = 1.0
        marker.scale.x = scale
        marker.scale.y = scale
        marker.scale.z = scale
        marker.color.r = 1.0
        marker.color.g = 0.2
        marker.color.b = 0.2
        marker.color.a = alpha
        marker.lifetime.sec = int(lifetime)
        marker.lifetime.nanosec = int((lifetime - int(lifetime)) * 1e9)
        self.pub.publish(marker)
        print(
            f"MARKER_PUBLISHED frame={frame_id} scale={scale} "
            f"alpha={alpha} lifetime={lifetime}",
            flush=True,
        )


def main():
    rclpy.init()
    node = MarkerPublisher()
    try:
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.1)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        print("DONE node=marker_publisher", flush=True)
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
