// =====================================================================
// CH16 심화 C++판 — test_exercise.cpp (TODO 스텁 존재 확인)
// Python 원본: docs/ch16/ADV/R01/ch16_adv_ws/src/ch16_adv_observe/test/test_exercise.py
// =====================================================================
#include <stdexcept>

#include "ch16_adv_observe_cpp/exercise.hpp"
#include "gtest/gtest.h"

TEST(ExerciseStubs, TodoStubsPresent) {
  // Python assertRaises(NotImplementedError) 대응.
  EXPECT_THROW(ch16_adv_observe_cpp::design_repro_spec("증상"),
               std::logic_error);
  EXPECT_THROW(ch16_adv_observe_cpp::design_log_policy(5.0),
               std::logic_error);
  EXPECT_THROW(ch16_adv_observe_cpp::strengthen_stop_distance_tests(),
               std::logic_error);
}
