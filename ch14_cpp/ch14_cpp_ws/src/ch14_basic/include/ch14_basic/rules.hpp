// Python 원본 대응: ch14_ws/src/ch14_basic/ch14_basic/rules.py
// 2D 좌표 변환 판정 로직. ROS 없이도 시험할 수 있다.
// TF2가 내부에서 하는 일의 2D 축소판이다. 변환은 (x, y, yaw)로 표현하고,
// 부모 프레임 기준 자식 프레임의 위치·자세를 뜻한다. 점을 옮길 때는
// 회전을 먼저 적용하고 병진을 더한다.
#pragma once

#include <array>
#include <cmath>

namespace ch14_basic {

// [문법] constexpr 상수는 컴파일 시점에 값이 정해지는 상수다.
// Python 모듈 상수(LIDAR_OFFSET = (0.3, 0.0))에 해당하며,
// std::array<double, 2>는 "double 2개짜리 고정 배열" 타입이다.
// Python 튜플과 달리 원소 타입과 개수가 타입에 박혀 있다.
inline constexpr std::array<double, 2> kLidarOffset{0.3, 0.0};
inline constexpr std::array<double, 2> kCameraOffset{0.2, 0.0};
inline constexpr std::array<double, 2> kObstaclePoint{2.3, 0.0};

// [문법] struct는 Python의 dataclass/튜플 대용이다. 필드마다 타입을
// 선언하므로 transform[0] 대신 transform.x처럼 이름으로 접근한다.
struct Transform2D {
  double x;
  double y;
  double yaw;
};
struct Point2D {
  double x;
  double y;
};

// [문법] inline 함수는 헤더에 정의를 두기 위한 표시다. Python은 함수
// 정의가 곧 선언이지만, C++은 헤더/소스 분리가 기본이라 이 표시가 필요하다.
// 매개변수 const Transform2D& 는 "복사 없이 읽기 전용으로 받겠다"는 뜻.
inline Point2D apply_transform(const Transform2D & transform, const Point2D & point)
{
  const double cos_yaw = std::cos(transform.yaw);
  const double sin_yaw = std::sin(transform.yaw);
  // [문법] 중괄호 초기화 {a, b}는 Python 튜플 반환 (a, b)에 해당한다.
  return {transform.x + cos_yaw * point.x - sin_yaw * point.y,
          transform.y + sin_yaw * point.x + cos_yaw * point.y};
}

inline Transform2D compose(const Transform2D & outer, const Transform2D & inner)
{
  Point2D moved = apply_transform(outer, {inner.x, inner.y});
  return {moved.x, moved.y, outer.yaw + inner.yaw};
}

inline Point2D expected_obstacle_in_map(
  double base_x, double base_y, double base_yaw_deg)
{
  // [문법] M_PI는 수학 상수 매크로다. Python math.pi에 해당한다.
  Transform2D base{base_x, base_y, base_yaw_deg * M_PI / 180.0};
  Transform2D lidar = compose(base, {kLidarOffset[0], kLidarOffset[1], 0.0});
  return apply_transform(lidar, {kObstaclePoint[0], kObstaclePoint[1]});
}

// [문법] 기본 인자(tolerance_m = 0.02)는 Python 기본 인자와 같다.
inline bool within_tolerance(
  const Point2D & actual, const Point2D & expected, double tolerance_m = 0.02)
{
  return std::abs(actual.x - expected.x) <= tolerance_m &&
         std::abs(actual.y - expected.y) <= tolerance_m;
}

}  // namespace ch14_basic
