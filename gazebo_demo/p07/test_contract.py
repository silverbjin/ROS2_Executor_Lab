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
