// Shared contract cases (P03 section 4). Same table as the pytest suite.
// TODO-4 (student): add a case of your own and explain why v=1 is weak.
#include <gtest/gtest.h>
#include <cmath>
#include <limits>
#include <stdexcept>
#include "ch16_safety_cpp/safety.hpp"
using ch16_safety_cpp::compute_stop_distance;
TEST(StopDistance, V2Decel2) { EXPECT_NEAR(compute_stop_distance(2.0, 2.0), 1.0, 1e-9); }
TEST(StopDistance, V3Decel1p5) { EXPECT_NEAR(compute_stop_distance(3.0, 1.5), 3.0, 1e-9); }
TEST(StopDistance, ZeroSpeed) { EXPECT_DOUBLE_EQ(compute_stop_distance(0.0, 2.0), 0.0); }
TEST(StopDistance, NegativeSpeed) {
  EXPECT_THROW(compute_stop_distance(-1.0, 2.0), std::invalid_argument);
}
TEST(StopDistance, ZeroDecel) {
  EXPECT_THROW(compute_stop_distance(2.0, 0.0), std::invalid_argument);
}
TEST(StopDistance, NegativeDecel) {
  EXPECT_THROW(compute_stop_distance(2.0, -1.0), std::invalid_argument);
}
TEST(StopDistance, NanInf) {
  EXPECT_THROW(compute_stop_distance(std::nan(""), 2.0), std::invalid_argument);
  EXPECT_THROW(compute_stop_distance(2.0, std::numeric_limits<double>::infinity()),
               std::invalid_argument);
}
TEST(StopDistance, WrongFormulaCaughtAtV2) {
  auto wrong = [](double v, double a) { return v / (2.0 * a); };
  EXPECT_NEAR(wrong(1.0, 2.0), compute_stop_distance(1.0, 2.0), 1e-9);
  EXPECT_GT(std::abs(wrong(2.0, 2.0) - compute_stop_distance(2.0, 2.0)), 1e-9);
}
