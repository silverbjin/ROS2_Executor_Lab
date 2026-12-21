"""관찰 설계(LAB-A3): MarkerArray 3개 + 진단 상태 토픽을 함께 발행한다."""
import rclpy
from rclpy.executors import ExternalShutdownException
from diagnostic_msgs.msg import DiagnosticArray, DiagnosticStatus
from rclpy.node import Node
from visualization_msgs.msg import Marker, MarkerArray


class MarkerArrayPub(Node):
    def __init__(self):
        super().__init__("marker_array_pub")
        self.marker_pub = self.create_publisher(MarkerArray, "obstacle_markers", 10)
        self.diag_pub = self.create_publisher(DiagnosticArray, "diagnostics", 10)
        self.create_timer(0.5, self.tick)
        print("READY marker_array_pub", flush=True)

    def tick(self):
        now = self.get_clock().now().to_msg()
        array = MarkerArray()
        for i in range(3):
            m = Marker()
            m.header.frame_id = "map"
            m.header.stamp = now
            m.ns = "obstacles"
            m.id = i
            m.type = Marker.SPHERE
            m.action = Marker.ADD
            m.pose.position.x = 1.0 + i
            m.pose.position.y = 0.5 * i
            m.pose.orientation.w = 1.0
            m.scale.x = m.scale.y = m.scale.z = 0.3
            m.color.r, m.color.g, m.color.b, m.color.a = 1.0, 0.2, 0.2, 1.0
            array.markers.append(m)
        self.marker_pub.publish(array)
        diag = DiagnosticArray()
        diag.header.stamp = now
        status = DiagnosticStatus()
        status.level = DiagnosticStatus.OK
        status.name = "ch16_adv_observe"
        status.message = "markers=3 frame=map"
        diag.status.append(status)
        self.diag_pub.publish(diag)


def main():
    rclpy.init()
    node = MarkerArrayPub()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        print("DONE marker_array_pub", flush=True)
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
