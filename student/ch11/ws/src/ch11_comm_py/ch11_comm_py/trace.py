"""Adapted from the Ch10 trace/lifecycle pattern; no actuation."""
import json
import os
import time
from pathlib import Path

NS = '/ch11/lesson'
SERVICE = NS + '/add_two_ints'
CONFLICT = ('ROS_STATIC_PEERS', 'ROS_LOCALHOST_ONLY', 'ROS_DISCOVERY_SERVER',
            'FASTDDS_DEFAULT_PROFILES_FILE', 'FASTRTPS_DEFAULT_PROFILES_FILE', 'CYCLONEDDS_URI')


def check_env():
    if (os.getenv('ROS_DISTRO') != 'jazzy' or os.getenv('ROS_DOMAIN_ID') != '95'
            or os.getenv('ROS_AUTOMATIC_DISCOVERY_RANGE') != 'LOCALHOST'
            or any(os.getenv(k) for k in CONFLICT)):
        raise RuntimeError('DENIED: use exclusive Jazzy domain95 LOCALHOST without conflicting overrides')


def guard(node, name):
    check_env()
    if node.get_fully_qualified_name() != NS + '/' + name:
        raise RuntimeError('DENIED: unexpected node name or namespace')
    if node.get_parameter('use_sim_time').value:
        raise RuntimeError('DENIED: simulation time')
    if node.resolve_service_name(SERVICE) != SERVICE:
        raise RuntimeError('DENIED: service remapping')


def start_ticks():
    return int(Path('/proc/self/stat').read_text().rsplit(')', 1)[1].split()[19])


class Trace:
    def __init__(self, role):
        path = os.getenv('CH11_TRACE')
        self.file = Path(path).open('x', encoding='utf-8', buffering=1) if path else None
        self.role = role
        self.seq = 0

    def emit(self, event, **fields):
        self.seq += 1
        row = dict(schema_version=1, run_id=os.getenv('CH11_RUN_ID', 'manual'),
                   case_id=os.getenv('CH11_CASE_ID', 'manual'), role=self.role,
                   pid=os.getpid(), process_start_ticks=start_ticks(), seq=self.seq,
                   monotonic_ns=time.monotonic_ns(), event=event, fields=fields)
        if self.file:
            self.file.write(json.dumps(row, allow_nan=False) + '\n')
        print(json.dumps(row, allow_nan=False), flush=True)

    def close(self):
        if self.file:
            self.file.close()


def run_node(cls, args=None):
    import rclpy
    from rclpy.executors import ExternalShutdownException
    check_env()
    node = None
    rclpy.init(args=args)
    try:
        node = cls()
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        if node is not None:
            node.trace.emit('shutdown')
            node.trace.close()
            node.destroy_node()
        rclpy.try_shutdown()
    return 0
