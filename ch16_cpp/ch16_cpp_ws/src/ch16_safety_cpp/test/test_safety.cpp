// Shared contract cases (P03 section 4). Same table as the pytest suite.
// TODO-4 (student): add a case of your own and explain why v=1 is weak.
// 힌트(TODO-4): 지금 케이스가 왜 약한지부터 설명해 보라. 변수 하나만 바꿔 틀린 구현과 올바른 구현의 결과가 갈라지는 케이스와, 경계 입력을 다루는 케이스를 나눠 설계하라.
// 관련 슬라이드: 본편 S-10 「테스트 피라미드 — 생기기 전에 잡는 쪽으로」, S-19 「테스트하기 쉬운 구조 — 판정 로직을 분리합니다」, S-24 「예측: 잘못된 공식이 테스트를 통과할까요?」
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
