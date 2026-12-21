// Python 원본 대응: ch14_ws/src/ch14_time/ch14_time/rules.py
// 측정 시점 vs 현재 시점 lookup 차이 판정 로직. ROS 없이 시험한다.
#pragma once

#include <cmath>

namespace ch14_time {

inline constexpr double kSpeedMps = 0.5;
inline constexpr double kWaitS = 2.0;
inline constexpr double kToleranceM = 0.25;

inline double expected_diff(double speed_mps = kSpeedMps, double wait_s = kWaitS)
{
  return speed_mps * wait_s;
}

inline bool judge_diff(
  double diff_m, double speed_mps = kSpeedMps, double wait_s = kWaitS,
  double tolerance_m = kToleranceM)
{
  // 차이가 0에 가까우면 과거 시점 조회가 현재값으로 대체된 것이므로 FAIL.
  return std::abs(diff_m - expected_diff(speed_mps, wait_s)) <= tolerance_m;
}

}  // namespace ch14_time
