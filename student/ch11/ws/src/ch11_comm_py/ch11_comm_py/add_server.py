"""Student starter: fill S1, S2 then remove the explicit NOT_READY gate."""
from example_interfaces.srv import AddTwoInts
from rclpy.node import Node
from .trace import SERVICE, Trace, guard, run_node


class AddServer(Node):
    def __init__(self):
        super().__init__('add_server')
        guard(self, 'add_server')
        self.trace = Trace('server')
        # TODO S1: register the service and callback.
        raise NotImplementedError('S1')

    def on_request(self, request, response):
        # TODO S2: fill response and return it.
        raise NotImplementedError('S2')


TODO_READY = False  # set True only after completing S1 and S2


def main(args=None):
    if not TODO_READY:
        print('NOT_READY: S1/S2')
        return 1
    return run_node(AddServer, args)
