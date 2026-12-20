import unittest

from ch13_adv_discovery.rules import (check_config, discovery_env,
                                      validate_domain_id,
                                      validate_namespace,
                                      validate_server_addr)


class TestDiscoveryRules(unittest.TestCase):
    def test_server_addr(self):
        self.assertTrue(validate_server_addr("127.0.0.1:11811")[0])
        self.assertFalse(validate_server_addr("127.0.0.1")[0])
        self.assertFalse(validate_server_addr("127.0.0.1:99999")[0])

    def test_domain(self):
        self.assertTrue(validate_domain_id(53)[0])
        self.assertFalse(validate_domain_id(300)[0])
        self.assertEqual(validate_domain_id(150)[1], "warn_port_range")

    def test_namespace(self):
        self.assertTrue(validate_namespace("/robot1")[0])
        self.assertFalse(validate_namespace("robot1")[0])

    def test_check_config_and_env(self):
        self.assertEqual(check_config("127.0.0.1:11811", 53, "/robot1"), [])
        self.assertIn("SERVER_ADDR", check_config("bad", 53, "/robot1"))
        env = discovery_env("127.0.0.1:11811")
        self.assertEqual(env["ROS_AUTOMATIC_DISCOVERY_RANGE"], "OFF")


if __name__ == "__main__":
    unittest.main()
