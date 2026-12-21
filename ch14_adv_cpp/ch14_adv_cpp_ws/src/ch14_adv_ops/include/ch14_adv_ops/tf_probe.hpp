// Python 원본 대응: ch14_adv_ws/src/ch14_adv_ops/ch14_adv_ops/tf_probe.py
// 의 rotate_point/transform_point/yaw_deg_of 함수 부분.
// resilient_lookup도 같은 함수를 쓰므로 헤더로 분리했다.
// Python에서는 from .tf_probe import transform_point 한 줄이면 됐지만,
// C++에서는 공유 코드를 헤더(선언+inline 정의)로 빼는 것이 관례다.
#pragma once

#include <array>
#include <cmath>

#include "geometry_msgs/msg/transform_stamped.hpp"

namespace ch14_adv_ops {

// 쿼터니언 회전을 점에 적용한다 (v' = v + 2*cross(q_xyz, cross(q_xyz,v)+w*v)).
// [문법] std::array<double, 3> 반환은 Python 튜플 (x, y, z) 반환 대응이다.
inline std::array<double, 3> rotate_point(
  const geometry_msgs::msg::Quaternion & q,
  const std::array<double, 3> & point)
{
  double x = q.x, y = q.y, z = q.z, w = q.w;
  double px = point[0], py = point[1], pz = point[2];
  double cx = y * pz - z * py + w * px;
  double cy = z * px - x * pz + w * py;
  double cz = x * py - y * px + w * pz;
  return {px + 2.0 * (y * cz - z * cy),
          py + 2.0 * (z * cx - x * cz),
          pz + 2.0 * (x * cy - y * cx)};
}

inline std::array<double, 3> transform_point(
  const geometry_msgs::msg::TransformStamped & transform,
  const std::array<double, 3> & point)
{
  const auto & t = transform.transform.translation;
  auto rotated = rotate_point(transform.transform.rotation, point);
  return {t.x + rotated[0], t.y + rotated[1], t.z + rotated[2]};
}

inline double yaw_deg_of(
  const geometry_msgs::msg::TransformStamped & transform)
{
  const auto & q = transform.transform.rotation;
  double yaw = std::atan2(
    2.0 * (q.w * q.z + q.x * q.y),
    1.0 - 2.0 * (q.y * q.y + q.z * q.z));
  return yaw * 180.0 / M_PI;  // Python math.degrees 대응
}

}  // namespace ch14_adv_ops
