import unittest
from ch09_executor_lab.metrics import summarize
from ch09_executor_lab.race import trial

class TestEvidence(unittest.TestCase):
    def test_metrics(self):
        e=[('sensor_start',0,1,1),('control_start',10_000_000,-1,2),
           ('sensor_start',12_000_000,2,3),('control_start',30_000_000,-1,2),
           ('sensor_end',40_000_000,1,1),('sensor_end',50_000_000,2,3)]
        r=summarize(e)
        self.assertEqual(r['max_control_gap_ms'],20)
        self.assertEqual(r['sensor_windows_with_control'],2)
        self.assertEqual(r['sensor_overlap_pairs'],1)
    def test_empty(self):
        self.assertIsNone(summarize([])['max_control_gap_ms'])
    def test_race(self):
        self.assertEqual(trial(False),(1,10))
        self.assertEqual(trial(True),(2,20))
if __name__=='__main__': unittest.main()
