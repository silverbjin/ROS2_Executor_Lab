#include <gtest/gtest.h>
#include <limits>
#include "robot_utils/safety.hpp"

TEST(SafetyTest, ZeroSpeed) {
    EXPECT_DOUBLE_EQ(computeStopDistance(0.0), 0.0);
}
TEST(SafetyTest, IncreasesWithSpeed) {
    EXPECT_GT(computeStopDistance(2.0), computeStopDistance(1.0));
}
TEST(SafetyTest, Formula) {
    EXPECT_NEAR(computeStopDistance(2.0, 2.0), 1.0, 1e-6);
}
TEST(SafetyTest, NegativeSpeed) {
    EXPECT_THROW(computeStopDistance(-1.0), std::invalid_argument);
}
TEST(SafetyTest, ZeroDeceleration) {
    EXPECT_THROW(computeStopDistance(1.0, 0.0), std::invalid_argument);
}
TEST(SafetyTest, NonFiniteInput) {
    EXPECT_THROW(computeStopDistance(
        std::numeric_limits<double>::quiet_NaN()), std::invalid_argument);
}
TEST(SafetyTest, SpeedDoubled) {
    EXPECT_NEAR(computeStopDistance(2.0),
        4.0 * computeStopDistance(1.0), 1e-6);
}
TEST(SafetyTest, DecelerationDoubled) {
    EXPECT_NEAR(computeStopDistance(2.0, 2.0),
        computeStopDistance(2.0, 1.0) / 2.0, 1e-6);
}
