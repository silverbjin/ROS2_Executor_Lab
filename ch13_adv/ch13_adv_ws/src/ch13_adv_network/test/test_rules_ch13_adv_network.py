import pathlib
import unittest

from ch13_adv_network.rules import (RMW_CONFIG_ENV, check_xml_config,
                                    deterministic_drop, expected_received)

CONFIG = pathlib.Path(__file__).resolve().parent.parent / "config"


class TestNetworkRules(unittest.TestCase):
    def test_drop_deterministic(self):
        self.assertEqual([deterministic_drop(s, 30) for s in range(1, 11)],
                         [deterministic_drop(s, 30) for s in range(1, 11)])
        self.assertFalse(any(deterministic_drop(s, 0) for s in range(1, 101)))

    def test_expected_received(self):
        self.assertEqual(expected_received(100, 0), 100)
        self.assertEqual(expected_received(100, 30, retry=True), 100)
        got = expected_received(100, 30)
        self.assertTrue(55 <= got <= 85, got)

    def test_rmw_env_map(self):
        self.assertEqual(RMW_CONFIG_ENV["rmw_fastrtps_cpp"],
                         "FASTDDS_DEFAULT_PROFILES_FILE")
        self.assertEqual(RMW_CONFIG_ENV["rmw_cyclonedds_cpp"],
                         "CYCLONEDDS_URI")

    def test_config_xml(self):
        for name in ("fastdds_profile.xml", "cyclonedds.xml"):
            ok, _ = check_xml_config(CONFIG / name)
            self.assertTrue(ok, name)


if __name__ == "__main__":
    unittest.main()
