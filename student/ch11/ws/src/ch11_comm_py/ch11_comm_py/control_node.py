"""Student starter: P1/P2/P3, no velocity publishing."""
import math
from rcl_interfaces.msg import SetParametersResult
from rclpy.node import Node
from rclpy.parameter import Parameter
from .trace import Trace, guard, run_node


class ControlNode(Node):
    def __init__(self):
        super().__init__('control_node')
        guard(self, 'control_node')
        self.trace = Trace('control')
        # TODO P1: declare max_speed and register the timer/validator.
        raise NotImplementedError('P1')

    def validate(self, parameters):
        for p in parameters:
            if p.name == 'max_speed' and (p.type_ != Parameter.Type.DOUBLE or
                    not math.isfinite(p.value) or not 0.0 <= p.value <= 1.0):
                return SetParametersResult(successful=False, reason='finite double [0,1] required')
            if p.name == 'use_sim_time' and p.value is not False:
                return SetParametersResult(successful=False, reason='simulation time forbidden')
        return SetParametersResult(successful=True)

    def tick(self):
        # TODO P2/P3: read current max_speed, compute and trace nonphysical output.
        raise NotImplementedError('P2/P3')


TODO_READY = False  # set True only after completing P1/P2/P3


def main(args=None):
    if not TODO_READY:
        print('NOT_READY: P1/P2/P3')
        return 1
    return run_node(ControlNode,args)
