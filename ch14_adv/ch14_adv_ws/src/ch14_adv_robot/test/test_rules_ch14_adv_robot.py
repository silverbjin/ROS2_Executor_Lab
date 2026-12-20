import pathlib
import unittest

from ch14_adv_robot.rules import check_urdf_text

URDF_DIR = pathlib.Path(__file__).resolve().parent.parent / "urdf"


class TestStandardCheck(unittest.TestCase):
    def test_good_urdf_has_no_violations(self):
        text = (URDF_DIR / "adv_robot.urdf").read_text()
        self.assertEqual(check_urdf_text(text), [])

    def test_violation_urdf_names_three_violations(self):
        text = (URDF_DIR / "adv_robot_axis_violation.urdf").read_text()
        violations = check_urdf_text(text)
        self.assertEqual(sorted(violations),
                         ["AXIS:lidar_link", "MISSING:camera_link",
                          "NAME:Camera_Link"])

    def test_leading_slash_name_is_violation(self):
        text = (URDF_DIR / "adv_robot.urdf").read_text().replace(
            'name="lidar_link"', 'name="/lidar_link"', 1)
        self.assertIn("NAME:/lidar_link", check_urdf_text(text))


if __name__ == "__main__":
    unittest.main()
