"""D02 order validity contract; simulation only."""
import math
VALID_ORDER = "T01"
SPEED = 0.08
TTL = 0.6
MAX_RUN = 6.0

class OrderState:
    def __init__(self):
        self.last = None
        self.first = None
    def receive(self, value, now):
        if not math.isfinite(now):
            raise ValueError("non-finite clock")
        if value == VALID_ORDER and self.first is None:
            self.first = now
        self.last = now if value == VALID_ORDER else None
    def speed(self, now):
        if self.last is None or not math.isfinite(now):
            return 0.0
        return SPEED if 0 <= now-self.last <= TTL and 0 <= now-self.first <= MAX_RUN else 0.0
