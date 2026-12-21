// Python 원본 대응: ch14_adv_ws/src/ch14_adv_calib/ch14_adv_calib/rules.py
// LAB-A3 외인 오차 예측·보정 판정 로직. ROS 없이 시험한다.
// 각도 오차 a(rad)로 거리 d(m) 앞 점이 틀어지는 양은 현(chord) 길이
// 2*d*sin(a/2)이며, 계약 고정값은 a=0.03 rad, d=10 m -> 0.300 m다.
#pragma once

#include <cmath>
#include <utility>

namespace ch14_adv_calib {

inline constexpr double kYawErrorRad = 0.03;
inline constexpr double kObstacleDistanceM = 10.0;
inline constexpr double kLidarOffsetXM = 0.3;
inline constexpr double kErrorToleranceM = 0.03;
inline constexpr double kCorrectedMaxM = 0.02;

// [문법] std::pair<double, double>는 Python 튜플 (x, y)에 해당한다.
// .first/.second로 접근한다.
using Point = std::pair<double, double>;

inline double predicted_error_m(
  double yaw_error_rad = kYawErrorRad, double distance_m = kObstacleDistanceM)
{
  return 2.0 * distance_m * std::sin(std::abs(yaw_error_rad) / 2.0);
}

inline Point nominal_point()
{
  return {kLidarOffsetXM + kObstacleDistanceM, 0.0};
}

// [문법] 포인터 매개변수 const Point* 는 "없을 수도 있는 값"을 표현한다.
// Python의 nominal=None 기본 인자에 해당하며, nullptr이 None이다.
inline double point_error_m(const Point & measured, const Point * nominal = nullptr)
{
  Point base = nominal != nullptr ? *nominal : nominal_point();
  // std::hypot은 Python math.hypot과 같다. *nominal은 포인터 역참조다.
  return std::hypot(measured.first - base.first, measured.second - base.second);
}

inline bool judge_injected(const Point & measured)
{
  return std::abs(point_error_m(measured) - predicted_error_m()) <=
         kErrorToleranceM;
}

inline bool judge_corrected(const Point & measured)
{
  return point_error_m(measured) <= kCorrectedMaxM;
}

inline double required_correction_rad(
  double measured_y_m, double distance_m = kObstacleDistanceM)
{
  // 부호가 핵심이다: 점이 +y로 틀어졌으면 보정은 음의 yaw다.
  return -std::atan2(measured_y_m, distance_m);
}

}  // namespace ch14_adv_calib
