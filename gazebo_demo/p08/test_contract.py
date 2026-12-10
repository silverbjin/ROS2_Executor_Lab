import math,unittest
from gazebo_demo.p08.contract import *
class Contract(unittest.TestCase):
 def test_routes(self):
    for t in TABLES:
        self.assertGreater(route_clearance(t),1.1)
        self.assertEqual(route(t)[1],(0.,0.))
 def test_scan(self):
    r=[math.inf]*360;r[0]=1.1;r[180]=.5
    self.assertEqual(scan_clearances(r,0,math.pi/180,.12,3.5),(1.1,.5))
    r[20]=math.nan
    self.assertIsNone(scan_clearances(r,0,math.pi/180,.12,3.5))
 def test_clear(self):
    s=Snapshot((0,0,0,0,0),1,(1.2,.8),1,1,1)
    self.assertIsNone(guard(1.1,s,.08,.2))
    self.assertEqual(guard(1.4,s,.08,0),"odom_stale")
 def test_stale(self):
    self.assertEqual(guard(1.4,Snapshot((0,0,0,0,0),1.3,(1.2,.8),1,1.3,1.3),.08,0),"scan_stale")
 def test_clearance(self):
    self.assertEqual(guard(1,Snapshot((0,0,0,0,0),1,(.9,.5),1,1,1),.08,0),"front_clearance")
    self.assertEqual(guard(1,Snapshot((0,0,0,0,0),1,(1.2,.39),1,1,1),0,.2),"footprint_clearance")
 def test_motion(self):
    self.assertEqual(command((0,0,0,0,0),(0,0),0),(0,0,True))
    v,w,done=command((0,0,0,0,0),(0,1))
    self.assertEqual(v,0);self.assertGreater(w,0);self.assertFalse(done)
 def test_liveness(self):
    self.assertEqual(guard(1,Snapshot((0,0,0,0,0),1,(1.2,.8),1,1,.3),.08,0),"order_stale")
    self.assertEqual(guard(1.1,Snapshot((0,0,0,0,0),1,(1.2,.8),1,0,1),.08,0),"image_stale")

class ProfileContract(unittest.TestCase):
 def test_lidar_camera_fields_only(self):
    import tempfile
    from pathlib import Path
    from xml.etree import ElementTree as E
    from gazebo_demo.p08.scene import reduce_camera_resolution,configure_lidar_rate
    raw='<sdf><sensor name="camera" type="camera"><update_rate>10</update_rate><camera><image><width>640</width><height>480</height></image></camera></sensor><sensor name="hls_lfcd_lds" type="gpu_lidar"><update_rate>10</update_rate><pose>0 0 0 0 0 0</pose></sensor></sdf>'
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/"model.sdf";p.write_text(raw)
        reduce_camera_resolution(p);configure_lidar_rate(p,20)
        e=E.fromstring(raw)
        e.find(".//camera/image/width").text="320";e.find(".//camera/image/height").text="240"
        e.find(".//sensor[@type='gpu_lidar']/update_rate").text="20"
        self.assertEqual(E.tostring(E.parse(p).getroot()),E.tostring(e))
        with self.assertRaises(ValueError):configure_lidar_rate(p,30)

class PhysicsProfileContract(unittest.TestCase):
 def test_step_only(self):
    import tempfile
    from pathlib import Path
    from xml.etree import ElementTree as E
    from gazebo_demo.p08.scene import configure_physics_step
    raw='<sdf><world><physics><max_step_size>0.001</max_step_size><real_time_factor>1</real_time_factor></physics><model name="table"><pose>1 2 0 0 0 0</pose></model></world></sdf>'
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/"world.sdf";p.write_text(raw);configure_physics_step(p,2)
        expected=E.fromstring(raw);expected.find(".//max_step_size").text="0.002"
        self.assertEqual(E.tostring(E.parse(p).getroot()),E.tostring(expected))
        with self.assertRaises(ValueError):configure_physics_step(p,3)
