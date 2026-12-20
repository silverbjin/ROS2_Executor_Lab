"""lifecycle 노드 묶음의 한 멤버. fail_configure로 전이 실패를 주입한다."""
import rclpy
from rclpy.lifecycle import LifecycleNode, TransitionCallbackReturn
from std_msgs.msg import String

class ManagedNode(LifecycleNode):
    def __init__(self):
        super().__init__("managed_node")
        self.declare_parameter("fail_configure", False)
        self.pub = None
        self.timer = None
        self.count = 0
        print(f"READY node={self.get_name()} state=unconfigured", flush=True)
    def on_configure(self, state):
        if self.get_parameter("fail_configure").value:
            print(f"TRANSITION_FAILURE node={self.get_name()} "
                  "transition=configure injected=true", flush=True)
            return TransitionCallbackReturn.FAILURE
        self.pub = self.create_lifecycle_publisher(String, "heartbeat", 10)
        self.timer = self.create_timer(0.5, self.tick)
        print(f"STATE node={self.get_name()} state=inactive", flush=True)
        return TransitionCallbackReturn.SUCCESS
    def on_activate(self, state):
        print(f"STATE node={self.get_name()} state=active", flush=True)
        return super().on_activate(state)
    def on_deactivate(self, state):
        print(f"STATE node={self.get_name()} state=inactive", flush=True)
        return super().on_deactivate(state)
    def on_cleanup(self, state):
        if self.timer is not None:
            self.destroy_timer(self.timer); self.timer = None
        if self.pub is not None:
            self.destroy_lifecycle_publisher(self.pub); self.pub = None
        print(f"STATE node={self.get_name()} state=unconfigured", flush=True)
        return TransitionCallbackReturn.SUCCESS
    def on_shutdown(self, state):
        print(f"STATE node={self.get_name()} state=finalized", flush=True)
        return TransitionCallbackReturn.SUCCESS
    def tick(self):
        if self.pub is not None and self.pub.is_activated:
            self.count += 1
            msg = String(); msg.data = f"{self.get_name()} {self.count}"
            self.pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = ManagedNode()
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
