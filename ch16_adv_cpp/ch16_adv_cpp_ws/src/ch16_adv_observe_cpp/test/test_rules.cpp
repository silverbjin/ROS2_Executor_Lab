// =====================================================================
// CH16 심화 C++판 — test_rules.cpp (gtest)
// Python 원본: docs/ch16/ADV/R01/ch16_adv_ws/src/ch16_adv_observe/test/test_rules.py
// =====================================================================
#include <algorithm>
#include <cmath>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>

#include "ch16_adv_observe_cpp/rules.hpp"
#include "gtest/gtest.h"

using namespace ch16_adv_observe_cpp;  // 테스트에서는 짧게 쓰기 위해
                                       // 네임스페이스 전체를 연다.

TEST(ReproSpec, CompleteSpec) {
  ReproSpec spec{{"symptom", std::string("간헐 정지")},
                 {"condition", std::string("주행 중")},
                 {"input", std::string("signal")},
                 {"expected", std::string("계속 주행")},
                 {"actual", std::string("정지")},
                 {"removed_variables",
                  std::vector<std::string>{"조명"}}};
  EXPECT_TRUE(validate_repro_spec(spec).empty());
}

TEST(ReproSpec, MissingFieldsDetected) {
  ReproSpec spec{{"symptom", std::string("멈춤")}};
  EXPECT_EQ(validate_repro_spec(spec),
            (std::vector<std::string>{"condition", "input", "expected",
                                      "actual", "removed_variables"}));
}

TEST(Verdicts, Regression) {
  EXPECT_TRUE(regression_verdict(24, 10));
  EXPECT_FALSE(regression_verdict(0, 10));
}

TEST(Verdicts, LogPolicy) {
  EXPECT_TRUE(log_policy_ok(12, 4.0, 5.0, true));
  EXPECT_FALSE(log_policy_ok(80, 4.0, 5.0, true));
  EXPECT_FALSE(log_policy_ok(12, 4.0, 5.0, false));
}

TEST(Timing, JitterStats) {
  const auto s = jitter_stats({0.1, 0.1, 0.6});
  EXPECT_EQ(s.count, 3u);
  EXPECT_NEAR(s.max, 0.6, 1e-9);
}

TEST(Timing, TimingAnomaly) {
  // [문법] vector(개수, 값) 생성자 — Python [0.1]*10 대응.
  EXPECT_FALSE(timing_anomaly(std::vector<double>(10, 0.1), 0.1));
  std::vector<double> intervals(9, 0.1);
  intervals.push_back(0.6);
  EXPECT_TRUE(timing_anomaly(intervals, 0.1));
}

TEST(StopDistance, Values) {
  EXPECT_EQ(compute_stop_distance(0.0, 2.0), 0.0);
  EXPECT_EQ(compute_stop_distance(2.0, 2.0), 1.0);
  EXPECT_EQ(compute_stop_distance(3.0, 1.5), 3.0);
}

TEST(StopDistance, WrongFormulaCaught) {
  auto wrong = [](double v, double a) { return v / (2.0 * a); };
  EXPECT_NEAR(wrong(1.0, 2.0), compute_stop_distance(1.0, 2.0), 1e-9);
  EXPECT_GT(std::abs(wrong(2.0, 2.0) - compute_stop_distance(2.0, 2.0)),
            1e-9);
}

TEST(StopDistance, MonotonicProperty) {
  std::vector<double> values;
  for (double v : {0.5, 1.0, 1.5, 2.0}) {
    values.push_back(compute_stop_distance(v, 2.0));
  }
  // [문법] std::is_sorted — Python values == sorted(values) 대응.
  EXPECT_TRUE(std::is_sorted(values.begin(), values.end()));
}

TEST(StopDistance, BoundaryErrors) {
  // [문법] 구조적 바인딩 auto [v, a] — Python for v, a in [...] 대응.
  const std::vector<std::pair<double, double>> cases = {
      {-1.0, 2.0},
      {1.0, 0.0},
      {1.0, -1.0},
      {std::numeric_limits<double>::quiet_NaN(), 2.0},
      {1.0, std::numeric_limits<double>::infinity()}};
  for (const auto& [v, a] : cases) {
    EXPECT_THROW(compute_stop_distance(v, a), std::invalid_argument);
  }
}
