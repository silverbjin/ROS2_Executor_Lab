import unittest
from gazebo_demo.p07.model import safe_speed,mean_sample
class Contract(unittest.TestCase):
    def test_clear(self):self.assertEqual(safe_speed(1.,(1.2,.9),.9),.08)
    def test_obstacle(self):self.assertEqual(safe_speed(1.,(1.05,.9),.9),0.)
    def test_stale_scan(self):self.assertEqual(safe_speed(1.,(1.2,.5),.9),0.)
    def test_stale_odom(self):self.assertEqual(safe_speed(1.,(1.2,.9),.5),0.)
    def test_missing(self):self.assertEqual(safe_speed(1.,None,.9),0.)
    def test_nan(self):self.assertEqual(safe_speed(1.,(float("nan"),.9),.9),0.)
    def test_future(self):self.assertEqual(safe_speed(1.,(1.2,2.),.9),0.)
    def test_limit(self):self.assertEqual(safe_speed(1.,(1.2,.9),.9,speed=.9),.08)
    def test_image(self):self.assertEqual(mean_sample(bytes([0,100,200]),1),100.)
    def test_empty_image(self):
        with self.assertRaises(ValueError):mean_sample(b"")

class ProfileContract(unittest.TestCase):
    def test_camera_only(self):
        import tempfile
        from pathlib import Path
        from xml.etree import ElementTree as ET
        from gazebo_demo.p07.d10_profile import make_model
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/"source.sdf";dst=Path(tmp)/"candidate.sdf"
            raw='<sdf><model><sensor name="camera" type="camera"><update_rate>30</update_rate></sensor><sensor name="hls_lfcd_lds" type="gpu_lidar"><update_rate>10</update_rate></sensor></model></sdf>'
            src.write_text(raw)
            self.assertEqual(make_model(src,dst,10)["lidar_hz"],10)
            self.assertEqual(src.read_text(),raw)
            self.assertEqual([e.text for e in ET.parse(dst).findall(".//update_rate")],["10","10"])
            with self.assertRaises(ValueError):make_model(src,src,10)
            with self.assertRaises(ValueError):make_model(src,dst,10)
