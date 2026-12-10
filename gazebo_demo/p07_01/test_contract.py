import unittest
from model import OrderState, SPEED
class TestOrder(unittest.TestCase):
    def test_initial_stop(self): self.assertEqual(OrderState().speed(0),0)
    def test_valid_order(self):
        x=OrderState();x.receive("T01",1);self.assertEqual(x.speed(1.2),SPEED)
    def test_timeout(self):
        x=OrderState();x.receive("T01",1);self.assertEqual(x.speed(1.61),0)
    def test_invalid_order(self):
        x=OrderState();x.receive("T01",1);x.receive("T99",1.1);self.assertEqual(x.speed(1.2),0)
    def test_refresh(self):
        x=OrderState();x.receive("T01",1);x.receive("T01",1.5);self.assertEqual(x.speed(1.9),SPEED)
    def test_hard_limit(self):
        x=OrderState();x.receive("T01",1);x.receive("T01",7.1);self.assertEqual(x.speed(7.2),0)
    def test_clock(self):
        x=OrderState();x.receive("T01",1);self.assertEqual(x.speed(.9),0);self.assertEqual(x.speed(float("nan")),0)
if __name__=="__main__": unittest.main()
