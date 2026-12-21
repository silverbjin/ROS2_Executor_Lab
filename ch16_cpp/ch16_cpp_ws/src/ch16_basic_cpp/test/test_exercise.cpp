// =====================================================================
// CH16 본편 C++판 — test_exercise.cpp (TODO-4 스텁)
// Python 원본: docs/ch16/P04/R01/ch16_ws/src/ch16_basic/test/test_exercise.py
// v=1.0 케이스만 있어 잘못된 공식(v/(2a), 제곱 누락)도 통과한다(F-05).
// P03 §4 표에서 v!=1 케이스와 경계 케이스를 추가하라.
// =====================================================================
#include "gtest/gtest.h"

TEST(ExerciseStub, V1CaseOnly) {
  // TODO-4: compute_stop_distance_exercise를 include하고 케이스를 추가하라.
  EXPECT_NEAR(1.0 * 1.0 / (2.0 * 2.0), 0.25, 1e-9);
}
