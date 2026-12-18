import rclpy
from rclpy.lifecycle import LifecycleNode, TransitionCallbackReturn
from std_msgs.msg import String

class LifecycleTalker(LifecycleNode):
    def __init__(self):
        super().__init__("lifecycle_talker")
        self.pub = None
        self.timer = None
        self.count = 0
        print("READY node=lifecycle_talker state=unconfigured", flush=True)
    def on_configure(self, state):
        self.pub = self.create_lifecycle_publisher(String, "lifecycle_chatter", 10)
        self.timer = self.create_timer(0.2, self.tick)
        print("STATE inactive", flush=True)
        return TransitionCallbackReturn.SUCCESS
    def on_activate(self, state):
        print("STATE active", flush=True)
        return super().on_activate(state)
    def on_deactivate(self, state):
        print("STATE inactive", flush=True)
        return super().on_deactivate(state)
    def on_cleanup(self, state):
        if self.timer is not None:
            self.destroy_timer(self.timer); self.timer = None
        if self.pub is not None:
            self.destroy_lifecycle_publisher(self.pub); self.pub = None
        print("STATE unconfigured", flush=True)
        return TransitionCallbackReturn.SUCCESS
    def on_shutdown(self, state):
        print("STATE finalized", flush=True)
        return TransitionCallbackReturn.SUCCESS
    def tick(self):
        if self.pub is not None and self.pub.is_activated:
            self.count += 1
            msg = String(); msg.data = f"lifecycle {self.count}"
            self.pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = LifecycleTalker()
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
