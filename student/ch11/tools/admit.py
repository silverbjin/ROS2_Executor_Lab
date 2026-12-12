"""Adapted from Ch10 admission; inspect graph, never stop unrelated jobs."""
import os
import time
import rclpy
from rclpy.node import Node
from rclpy.action.graph import get_action_names_and_types, get_action_server_names_and_types_by_node
from ch11_comm_py.trace import check_env


def snapshot(node):
    names = sorted([list(x) for x in node.get_node_names_and_namespaces()])
    topics = sorted([[n, sorted(t)] for n,t in node.get_topic_names_and_types()])
    services = sorted([[n, sorted(t)] for n,t in node.get_service_names_and_types()])
    actions = sorted([[n, sorted(t)] for n,t in get_action_names_and_types(node)])
    servers = [[n,ns,get_action_server_names_and_types_by_node(node,n,ns)] for n,ns in names]
    return dict(nodes=names,topics=topics,services=services,actions=actions,servers=servers)


def safe(snap, allowed):
    names = [tuple(n) for n in snap['nodes']]
    if len(names) != len(set(names)) or any(n not in allowed for n in names):
        raise RuntimeError('DENIED unexpected/duplicate graph node: '+str(names))
    for name, types in snap['topics']:
        if name.endswith('/cmd_vel') or any(t in ('geometry_msgs/msg/Twist','geometry_msgs/msg/TwistStamped') for t in types):
            raise RuntimeError('DENIED actuation endpoint: '+name)
        if name not in ('/rosout','/parameter_events') and not name.startswith('/ch11/lesson/'):
            raise RuntimeError('DENIED unknown topic: '+name)
    for name,types in snap['services']:
        if not (name.startswith('/ch11/lesson/') or any(name.startswith('/'+n+'/') for n,ns in allowed if ns=='/')):
            raise RuntimeError('DENIED unknown service: '+name)
    if any(n!='/ch11/lesson/fibonacci' or types!=['action_tutorials_interfaces/action/Fibonacci'] for n,types in snap['actions']):
        raise RuntimeError('DENIED unknown action')


def empty(node):
    allowed={(node.get_name(),node.get_namespace())}
    time.sleep(2)
    end=time.monotonic()+2
    while True:
        snap=snapshot(node)
        safe(snap,allowed)
        if time.monotonic()>=end:
            return snap
        time.sleep(.2)


def main():
    check_env()
    rclpy.init()
    node=Node('ch11_admission_probe',enable_rosout=False)
    try:
        print(empty(node))
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__=='__main__':
    main()
