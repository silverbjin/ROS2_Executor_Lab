"""Synthetic evidence tests; they are not ROS runtime measurements."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from check_matrix import PLANS,label,validate

def fixture(study,repeat=1):
    out=[]
    for mode,n,work,loop in PLANS[study]:
        for _ in range(1 if mode=='no_spin' else repeat):
            r=dict(trial=str(len(out)),condition=label(mode,n,work,loop,3.0),mode=mode,work=work,threads=str(1 if mode in ('single','single_split','offload','once','no_spin') else n),delay_s='3.0',result='ACK',stop_to_ack_ms='20',stop_to_callback_ms='15',ai_observed_ms='3000',worker_cpu_ms='10',ai_cpu_ms='2',virtual_travel_px='60',boundary_crossed='0',control_samples='30',sensor_samples='15',control_p95_ms='55',control_max_ms='60',sensor_p95_ms='110',sensor_max_ms='120')
            if mode in ('single','default'):
                r.update(stop_to_ack_ms='2750',stop_to_callback_ms='2740',virtual_travel_px='660',boundary_crossed='1')
            if mode=='no_spin': r.update(result='TIMEOUT',stop_to_ack_ms='',stop_to_callback_ms='',ai_observed_ms='')
            out.append(r)
    return out

class MatrixTest(unittest.TestCase):
    def test_all_studies(self):
        for study in PLANS: self.assertEqual(validate(fixture(study),study,1),[])
    def test_missing_trial(self): self.assertTrue(validate(fixture('basic')[:-1],'basic',1))
    def test_duplicate_id(self):
        r=fixture('basic');r[1]['trial']=r[0]['trial'];self.assertTrue(validate(r,'basic',1))
    def test_expected_timeout_not_error(self):
        r=fixture('spin');r[0]['result']='ERROR';self.assertTrue(validate(r,'spin',1))
    def test_nonfinite_metric(self):
        r=fixture('basic');r[2]['stop_to_ack_ms']='nan';self.assertTrue(validate(r,'basic',1))
    def test_wrong_metadata(self):
        r=fixture('basic');r[2]['threads']='1';self.assertTrue(validate(r,'basic',1))
    def test_boundary_contrast(self):
        r=fixture('basic');r[2]['boundary_crossed']='1';self.assertTrue(validate(r,'basic',1))
    def test_missing_periodic_samples(self):
        r=fixture('application');r[2]['control_samples']='0';self.assertTrue(validate(r,'application',1))
    def test_invalid_time_order(self):
        r=fixture('basic');r[2]['stop_to_callback_ms']='30';self.assertTrue(validate(r,'basic',1))
if __name__=='__main__': unittest.main()
