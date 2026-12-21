// Python 원본 대응: ch14_adv_ws/src/ch14_adv_fleet/ch14_adv_fleet/rules.py
// LAB-A4/A5 판정 로직. ROS 없이 시험한다.
// 다중 로봇 분리는 토픽 네임스페이스가 아니라 프레임 이름 접두사가
// 결정한다. 스탬프 오프셋 오차는 회전 속도 x 오프셋이다.
#pragma once

#include <cmath>
#include <string>

namespace ch14_adv_fleet {

inline constexpr double kOmegaRadS = 0.5;
inline constexpr double kStampWaitS = 0.4;
inline constexpr double kDiffToleranceRad = 0.06;

// 네임스페이스 접두사가 붙은 프레임 이름. 빈 네임스페이스면 그대로.
inline std::string frame_name(
  const std::string & name_space, const std::string & frame)
{
  // [문법] 매개변수 이름으로 namespace를 쓸 수 없다(예약어).
  // Python에서는 가능했던 이름이 C++ 키워드와 겹치는 대표 사례다.
  std::string trimmed = name_space;
  while (!trimmed.empty() && trimmed.front() == '/') {
    trimmed.erase(trimmed.begin());
  }
  while (!trimmed.empty() && trimmed.back() == '/') {
    trimmed.pop_back();
  }
  return trimmed.empty() ? frame : trimmed + "/" + frame;
}

inline double stamp_yaw_error_rad(
  double omega_rad_s = kOmegaRadS, double offset_s = kStampWaitS)
{
  return omega_rad_s * offset_s;
}

inline bool judge_yaw_diff(double diff_rad)
{
  return std::abs(std::abs(diff_rad) - stamp_yaw_error_rad()) <=
         kDiffToleranceRad;
}

}  // namespace ch14_adv_fleet
