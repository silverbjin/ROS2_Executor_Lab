// =====================================================================
// CH16 본편 C++판 — test_rules.cpp (gtest)
// Python 원본: docs/ch16/P04/R01/ch16_ws/src/ch16_basic/test/test_rules.py
// P03 §4 공유 계약 케이스. Python판·기존 gtest와 같은 표를 쓴다.
// [비교] unittest의 assertAlmostEqual -> EXPECT_NEAR,
// assertRaises -> EXPECT_THROW, assertEqual -> EXPECT_EQ 로 대응한다.
// =====================================================================
#include <cmath>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>

#include "ch16_basic_cpp/rules.hpp"
#include "gtest/gtest.h"

// [문법] using 선언: 긴 네임스페이스 이름을 짧게 쓴다.
// Python from ch16_basic.rules import compute_stop_distance 대응.
using ch16_basic_cpp::compute_stop_distance;
using ch16_basic_cpp::marker_display_ok;
using ch16_basic_cpp::marker_display_reasons;

// [문법] TEST(스위트, 케이스) 매크로가 테스트 함수를 만든다.
// Python class TestStopDistance(unittest.TestCase)의 메서드 대응.
TEST(StopDistance, V2Decel2) {
  EXPECT_NEAR(compute_stop_distance(2.0, 2.0), 1.0, 1e-9);
}

TEST(StopDistance, V3Decel1p5) {
  EXPECT_NEAR(compute_stop_distance(3.0, 1.5), 3.0, 1e-9);
}

TEST(StopDistance, ZeroSpeed) {
  EXPECT_EQ(compute_stop_distance(0.0, 2.0), 0.0);
}

TEST(StopDistance, NegativeSpeedIsError) {
  EXPECT_THROW(compute_stop_distance(-1.0, 2.0), std::invalid_argument);
}

TEST(StopDistance, ZeroDecelIsError) {
  EXPECT_THROW(compute_stop_distance(2.0, 0.0), std::invalid_argument);
}

TEST(StopDistance, NegativeDecelIsError) {
  EXPECT_THROW(compute_stop_distance(2.0, -1.0), std::invalid_argument);
}

TEST(StopDistance, NanAndInfAreErrors) {
  // [문법] std::numeric_limits<double>::quiet_NaN() — Python math.nan,
  // infinity()는 math.inf 대응.
  EXPECT_THROW(compute_stop_distance(
                   std::numeric_limits<double>::quiet_NaN(), 2.0),
               std::invalid_argument);
  EXPECT_THROW(compute_stop_distance(
                   2.0, std::numeric_limits<double>::infinity()),
               std::invalid_argument);
}

TEST(StopDistance, WrongFormulaCaughtAtV2) {
  // E-05/F-05: v/(2a)는 v=1에서 일치하지만 v=2에서 달라야 한다.
  // [문법] 람다를 변수에 담는다. auto는 타입 추론(Python의 동적
  // 타입과 달리 컴파일 시점에 타입이 확정된다).
  auto wrong = [](double v, double a) { return v / (2.0 * a); };
  EXPECT_NEAR(wrong(1.0, 2.0), compute_stop_distance(1.0, 2.0), 1e-9);
  EXPECT_GT(std::abs(wrong(2.0, 2.0) - compute_stop_distance(2.0, 2.0)),
            1e-9);
}

TEST(MarkerDisplay, Visible) {
  EXPECT_TRUE(marker_display_ok(0.5, 1.0, "map"));
}

TEST(MarkerDisplay, ScaleZero) {
  // [문법] vector 비교는 EXPECT_EQ로 원소까지 비교된다.
  EXPECT_EQ(marker_display_reasons(0.0, 1.0, "map"),
            std::vector<std::string>{"scale_zero"});
}

TEST(MarkerDisplay, AlphaZero) {
  EXPECT_EQ(marker_display_reasons(0.5, 0.0, "map"),
            std::vector<std::string>{"alpha_zero"});
}

TEST(MarkerDisplay, FrameMismatch) {
  EXPECT_EQ(marker_display_reasons(0.5, 1.0, "unknown_frame"),
            std::vector<std::string>{"frame_mismatch"});
}
