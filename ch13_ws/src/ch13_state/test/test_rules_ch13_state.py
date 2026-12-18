import unittest

from ch13_state.rules import late_join_receives, queue_model


class LateJoinTest(unittest.TestCase):
    def test_both_transient_local_receives(self):
        self.assertTrue(late_join_receives('transient_local', 'transient_local'))

    def test_volatile_subscriber_misses_old_state(self):
        self.assertFalse(late_join_receives('transient_local', 'volatile'))

    def test_volatile_publisher_keeps_nothing(self):
        self.assertFalse(late_join_receives('volatile', 'transient_local'))
        # 보관 깊이가 0이면 약속만 있고 남긴 메시지가 없다.
        self.assertFalse(late_join_receives(
            'transient_local', 'transient_local', depth=0))

    def test_queue_overflow(self):
        kept, dropped = queue_model([1, 2, 3, 4], depth=2)
        self.assertEqual(kept, [3, 4])
        self.assertEqual(dropped, 2)
        kept, dropped = queue_model([1, 2, 3], depth=1, history='keep_all')
        self.assertEqual((kept, dropped), ([1, 2, 3], 0))
        with self.assertRaises(ValueError):
            queue_model([1], depth=0)
