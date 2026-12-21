#include "ch16_safety_cpp/safety.hpp"
#include <cmath>
#include <stdexcept>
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
