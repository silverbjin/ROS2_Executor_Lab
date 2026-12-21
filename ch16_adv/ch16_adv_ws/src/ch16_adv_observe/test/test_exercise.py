import unittest

from ch16_adv_observe import exercise


class TestExerciseStubs(unittest.TestCase):
    def test_todo_stubs_present(self):
        for fn, arg in [(exercise.design_repro_spec, "증상"),
                        (exercise.design_log_policy, 5.0),
                        (exercise.strengthen_stop_distance_tests, None)]:
            with self.assertRaises(NotImplementedError):
                fn() if arg is None else fn(arg)


if __name__ == "__main__":
    unittest.main()
