"""IDs are synthetic sample labels, never physical sensor time."""
from std_msgs.msg import Int64
from sensor_msgs.msg import LaserScan

def msg_type(kind):
    if kind == 'seq':
        return Int64
    if kind == 'scan':
        return LaserScan
    raise ValueError(kind)

def encode(kind, seq):
    if type(seq) is not int or not 0 < seq < 1000000000:
        raise ValueError('sample ID outside synthetic range')
    if kind == 'seq':
        return Int64(data=seq)
    msg = LaserScan()
    msg.header.frame_id = 'ch13_mock'
    msg.header.stamp.sec = 0
    msg.header.stamp.nanosec = seq
    msg.angle_min, msg.angle_increment, msg.angle_max = -0.1, 0.1, 0.1
    msg.range_min, msg.range_max = 0.05, 10.0
    msg.ranges = [1.0, 1.1, 1.2]
    return msg

def decode(kind, msg):
    if kind == 'seq':
        seq = msg.data
    else:
        if msg.header.frame_id != 'ch13_mock' or msg.header.stamp.sec != 0:
            raise ValueError('foreign payload')
        seq = msg.header.stamp.nanosec
    if not 0 < seq < 1000000000:
        raise ValueError('bad ID')
    return seq
