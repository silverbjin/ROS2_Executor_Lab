// =====================================================================
// CH16 심화 C++판 — test_stop_distance.cpp (기존 gtest 재사용 + 주석)
// 원본: docs/ch16/ADV/R01/ch16_adv_ws/src/ch16_adv_test/test/test_stop_distance.cpp
// =====================================================================
#include <limits>

#include "ch16_adv_test_cpp/stop_distance.hpp"
#include "gtest/gtest.h"

using ch16_adv_test_cpp::compute_stop_distance;

TEST(StopDistance, Values) {
  EXPECT_DOUBLE_EQ(compute_stop_distance(0.0, 2.0), 0.0);
  EXPECT_DOUBLE_EQ(compute_stop_distance(2.0, 2.0), 1.0);
  EXPECT_DOUBLE_EQ(compute_stop_distance(3.0, 1.5), 3.0);
}
TEST(StopDistance, WrongFormulaCaughtAtVNotOne) {
  auto wrong = [](double v, double a) { return v / (2.0 * a); };
  EXPECT_DOUBLE_EQ(wrong(1.0, 2.0), compute_stop_distance(1.0, 2.0));
  EXPECT_NE(wrong(2.0, 2.0), compute_stop_distance(2.0, 2.0));
}
TEST(StopDistance, MonotonicProperty) {
  double prev = -1.0;
  for (double v : {0.5, 1.0, 1.5, 2.0, 3.0}) {
    double d = compute_stop_distance(v, 2.0);
    EXPECT_GT(d, prev);
    prev = d;
  }
}
TEST(StopDistance, BoundaryErrors) {
  EXPECT_THROW(compute_stop_distance(-1.0, 2.0), std::invalid_argument);
  EXPECT_THROW(compute_stop_distance(1.0, 0.0), std::invalid_argument);
  EXPECT_THROW(compute_stop_distance(1.0, -1.0), std::invalid_argument);
  EXPECT_THROW(compute_stop_distance(
                   std::numeric_limits<double>::quiet_NaN(), 2.0),
               std::invalid_argument);
  EXPECT_THROW(compute_stop_distance(
                   1.0, std::numeric_limits<double>::infinity()),
               std::invalid_argument);
}
