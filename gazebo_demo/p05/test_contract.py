import math
import unittest
from model import front_distance, StopLatch, intervals_ms

class Contract(unittest.TestCase):
    def test_front_ignores_invalid_and_side(self):
        self.assertEqual(front_distance([0.1, float('nan'), 1.2, float('inf'), 0.2], -0.4, 0.2, 0.12, 10.0), 1.2)
    def test_empty_front_returns_none(self):
        self.assertIsNone(front_distance([float('nan')], 0, 0.1, 0.12, 10.0))
    def test_stop_is_latched(self):
        s=StopLatch()
        self.assertEqual(s.speed(),0)
        s.start()
        self.assertAlmostEqual(s.speed(),.2)
        s.stop()
        s.start()
        self.assertEqual(s.speed(),0)
    def test_intervals_are_start_to_start(self):
        self.assertEqual(intervals_ms([1_000_000,21_000_000,101_000_000]),[20.0,80.0])
    def test_unordered_events_rejected(self):
        with self.assertRaises(ValueError): intervals_ms([2,1])

if __name__=='__main__': unittest.main()
