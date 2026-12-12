"""Student starter: complete C1/C2/C3, then enable the explicit TODO gate."""
import argparse
import sys
import rclpy
from rclpy.node import Node
from rclpy.executors import SingleThreadedExecutor
from rclpy.utilities import remove_ros_args
from example_interfaces.srv import AddTwoInts
from .trace import SERVICE, Trace, check_env, guard

TODO_READY = False


def request_once(node, executor, trace, a, b):
    # TODO C1: create client, bounded discovery <=5s, request fields.
    # TODO C2: call_async and bounded completion <=5s outside a callback.
    # TODO C3: handle result/exception/timeout (remove pending request), trace and return rc.
    # Contract rc: 0 success, 2 not ready, 3 response timeout, 4 error.
    raise NotImplementedError('C1/C2/C3')


def main(args=None):
    if not TODO_READY:
        print('NOT_READY: C1/C2/C3')
        return 1
    argv=list(sys.argv if args is None else ['add_client', *args])
    parser=argparse.ArgumentParser()
    parser.add_argument('a', type=int)
    parser.add_argument('b', type=int)
    try:
        values=parser.parse_args(remove_ros_args(args=argv)[1:])
        if any(abs(v)>1000 for v in (values.a,values.b)):
            raise ValueError('teaching range [-1000,1000]')
    except (SystemExit,ValueError):
        return 5
    check_env()
    node=executor=trace=None
    rclpy.init(args=argv)
    try:
        node=Node('add_client')
        guard(node,'add_client')
        trace=Trace('client')
        executor=SingleThreadedExecutor()
        executor.add_node(node)
        return request_once(node,executor,trace,values.a,values.b)
    except Exception as exc:
        if trace:trace.emit('error',error=type(exc).__name__)
        return 4
    finally:
        if executor is not None:executor.shutdown(timeout_sec=2.0)
        if trace:
            trace.emit('shutdown')
            trace.close()
        if node is not None:node.destroy_node()
        rclpy.try_shutdown()
