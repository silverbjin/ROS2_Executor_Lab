"""Simulation-only deterministic state and scan helpers."""
import math

def front_distance(ranges, angle_min, angle_increment, range_min, range_max, half_angle=math.radians(10)):
    valid=[]
    for i, value in enumerate(ranges):
        angle=angle_min+i*angle_increment
        angle=math.atan2(math.sin(angle),math.cos(angle))
        if abs(angle)<=half_angle and math.isfinite(value) and range_min<=value<=range_max:
            valid.append(value)
    return min(valid) if valid else None

class StopLatch:
    def __init__(self):
        self.running=False
        self.stopped=False
    def start(self):
        if not self.stopped: self.running=True
    def stop(self):
        self.running=False
        self.stopped=True
    def speed(self):
        return .2 if self.running and not self.stopped else 0.0

def intervals_ms(timestamps):
    if any(b<=a for a,b in zip(timestamps,timestamps[1:])):
        raise ValueError('timestamps must be strictly increasing')
    return [(b-a)/1e6 for a,b in zip(timestamps,timestamps[1:])]
