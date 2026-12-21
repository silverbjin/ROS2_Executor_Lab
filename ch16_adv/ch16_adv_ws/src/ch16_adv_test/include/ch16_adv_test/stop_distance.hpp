#pragma once
#include <cmath>
#include <stdexcept>

namespace ch16_adv_test {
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
}  // namespace ch16_adv_test
