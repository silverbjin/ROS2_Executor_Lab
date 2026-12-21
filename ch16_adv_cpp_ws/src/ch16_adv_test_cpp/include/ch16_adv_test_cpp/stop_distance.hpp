// =====================================================================
// CH16 심화 C++판 — stop_distance.hpp (기존 C++ 재사용 + 주석 보강)
// 원본: docs/ch16/ADV/R01/ch16_adv_ws/src/ch16_adv_test/include/ch16_adv_test/stop_distance.hpp
// Python 대응: ch16_adv_observe/rules.py compute_stop_distance.
// [문법] inline 함수: 헤더에 구현을 두어도 여러 파일이 include할 때
// 중복 정의 오류가 나지 않는다. 작은 함수는 이렇게 헤더에 두기도 한다.
// =====================================================================
#pragma once
#include <cmath>
#include <stdexcept>

namespace ch16_adv_test_cpp {
// 본편 정지거리 공식. 경계: v=0 -> 0, 음수 속도·decel<=0·비유한 -> 오류.
inline double compute_stop_distance(double v, double decel) {
  if (!std::isfinite(v) || !std::isfinite(decel)) {
    throw std::invalid_argument("non-finite input");
  }
  if (v < 0.0 || decel <= 0.0) {
    throw std::invalid_argument("v must be >= 0 and decel > 0");
  }
  return v * v / (2.0 * decel);
}
}  // namespace ch16_adv_test_cpp
