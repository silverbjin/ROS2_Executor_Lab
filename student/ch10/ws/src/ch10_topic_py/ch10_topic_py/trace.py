import json
import os
import time
from pathlib import Path
TOPIC = '/ch10/lesson/cmd_vel'
SEQ_TOPIC = '/ch10/lesson/sequence'

def guard(node, topic):
    if os.getenv('ROS_DOMAIN_ID') != '94' or os.getenv('ROS_AUTOMATIC_DISCOVERY_RANGE') != 'LOCALHOST':
        raise RuntimeError('Use isolated domain 94 / LOCALHOST')
    if node.resolve_topic_name(topic) != topic or node.get_parameter('use_sim_time').value:
        raise RuntimeError('Topic remapping and simulation time prohibited')

class Trace:
    def __init__(self, role):
        path = os.getenv('CH10_TRACE')
        self.file = Path(path).open('x', encoding='utf-8', buffering=1) if path else None
        self.role = role
    def emit(self, event, **fields):
        if self.file:
            row = dict(schema=1,run_id=os.getenv('CH10_RUN_ID','manual'),role=self.role,
                       pid=os.getpid(),event=event,ns=time.monotonic_ns(),**fields)
            self.file.write(json.dumps(row)+'\n')
    def close(self):
        if self.file:
            self.file.close()

def run_node(cls, args=None):
    import rclpy
    from rclpy.executors import ExternalShutdownException
    node = None
    rclpy.init(args=args)
    try:
        node = cls()
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        if node is not None:
            node.trace.close()
            node.destroy_node()
        rclpy.try_shutdown()
