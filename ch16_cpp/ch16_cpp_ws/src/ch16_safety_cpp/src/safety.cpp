// =====================================================================
// CH16 본편 C++판 — safety.cpp (기존 C++ 패키지 재사용 + 주석 보강)
// 원본: docs/ch16/P04/R01/ch16_ws/src/ch16_safety_cpp/src/safety.cpp
// Python 대응: rules.py compute_stop_distance. 예외 타입만
// ValueError -> std::invalid_argument로 바뀐다.
// =====================================================================
#include "ch16_safety_cpp/safety.hpp"

#include <cmath>      // std::isfinite (Python math.isfinite)
#include <stdexcept>  // std::invalid_argument (Python ValueError)

namespace ch16_safety_cpp {

double compute_stop_distance(double v, double decel) {
  if (!std::isfinite(v) || !std::isfinite(decel)) {
    throw std::invalid_argument("v and decel must be finite");
  }
  if (v < 0.0) {
    throw std::invalid_argument("v is a speed magnitude and must be >= 0");
  }
  if (decel <= 0.0) {
    throw std::invalid_argument("decel magnitude must be > 0");
  }
  return v * v / (2.0 * decel);
}

}  // namespace ch16_safety_cpp
