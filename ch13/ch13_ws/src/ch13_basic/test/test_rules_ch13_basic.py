import unittest

from ch13_basic.rules import Profile, compatible, scan_summary


class CompatibilityTest(unittest.TestCase):
    def test_reliable_pub_accepts_both(self):
        pub = Profile('reliable')
        self.assertEqual(compatible(pub, Profile('reliable')), (True, 'OK'))
        self.assertEqual(compatible(pub, Profile('best_effort')), (True, 'OK'))

    def test_best_effort_pub_rejects_reliable_sub(self):
        # 센서 발행 + 기본값 구독이라는 가장 흔한 실수가 이 조합이다.
        pub = Profile('best_effort')
        self.assertEqual(compatible(pub, Profile('reliable')),
                         (False, 'RELIABILITY'))
        self.assertEqual(compatible(pub, Profile('best_effort')), (True, 'OK'))

    def test_durability_requirement(self):
        volatile_pub = Profile('reliable', 'volatile')
        latched_sub = Profile('reliable', 'transient_local')
        self.assertEqual(compatible(volatile_pub, latched_sub),
                         (False, 'DURABILITY'))
        latched_pub = Profile('reliable', 'transient_local')
        self.assertEqual(compatible(latched_pub, latched_sub), (True, 'OK'))
        self.assertEqual(compatible(latched_pub, Profile('reliable')),
                         (True, 'OK'))

    def test_unknown_policy_and_summary(self):
        with self.assertRaises(ValueError):
            Profile('sometimes')
        self.assertEqual(scan_summary(1), 'scan seq=1 min_range=0.85m')
