import sys, unittest
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/x) for x in ('demo','tools')]
from core import Trial,p95
from analyze_results import summarize

class TestTrial(unittest.TestCase):
    def busy(self,t,now=1): t.receive(dict(trial=t.trial,event='busy',mode='single'),now)
    def test_blocking(self):
        t=Trial(0); self.busy(t); self.assertFalse(t.stop_due(1.249)); self.assertTrue(t.stop_due(1.25));t.requested=1.25
        t.receive(dict(trial=t.trial,event='done'),4);t.receive(dict(trial=t.trial,event='ack',entered=4.001),4.01)
        r=t.row(4.02);self.assertEqual(r['result'],'ACK');self.assertEqual(r['stop_to_ack_ms'],2760);self.assertEqual(r['boundary_crossed'],1)
    def test_concurrent(self):
        t=Trial(0);self.busy(t);t.requested=1.25;t.receive(dict(trial=t.trial,event='ack',entered=1.26),1.28)
        self.assertFalse(t.finished(1.3));self.assertEqual(t.motion(2),t.motion(3));t.receive(dict(trial=t.trial,event='done'),4)
        self.assertEqual(t.row(4)['boundary_crossed'],0)
    def test_timeout_missing_busy(self):
        t=Trial(0);self.assertFalse(t.stop_due(1));r=t.row(15);self.assertEqual(r['result'],'TIMEOUT');self.assertEqual(r['stop_to_ack_ms'],'')
    def test_late_and_wrong_id(self):
        t=Trial(0);t.receive(dict(trial='bad',event='busy'),1);self.assertIsNone(t.busy);self.busy(t,16);self.assertIsNone(t.busy)
    def test_periods(self):
        t=Trial(0);self.busy(t);t.receive(dict(event='periodic',kind='control',interval_ms=50),2);t.receive(dict(event='periodic',kind='control',interval_ms=250),3)
        self.assertEqual(t.row(3)['control_max_ms'],250);self.assertEqual(t.row(3)['sensor_max_ms'],'')
    def test_error(self):
        t=Trial(0);self.busy(t);t.receive(dict(trial=t.trial,event='error',reason='failed'),1);self.assertEqual(t.result(1),'ERROR')
    def test_p95(self): self.assertEqual(p95(list(range(1,21))),19);self.assertIsNone(p95([]))
    def test_summary(self):
        t=Trial(0);self.busy(t);t.requested=1.25;t.receive(dict(trial=t.trial,event='ack',entered=1.26),1.28);t.receive(dict(trial=t.trial,event='done'),4)
        a=t.row(4);b=Trial(0).row(15);b['mode']='single';r=summarize([a,b])[0];self.assertEqual(r['ack'],1);self.assertEqual(r['timeout'],1);self.assertEqual(r['mean_ms'],30)
if __name__=='__main__': unittest.main()
