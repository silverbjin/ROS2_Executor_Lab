// =====================================================================
// CH16 심화 C++판 — exercise.cpp (학생 TODO 스텁)
// Python 원본: docs/ch16/ADV/R01/ch16_adv_ws/src/ch16_adv_observe/ch16_adv_observe/exercise.py
// =====================================================================
#include "ch16_adv_observe_cpp/exercise.hpp"

#include <stdexcept>

namespace ch16_adv_observe_cpp {

// Python raise NotImplementedError 대응으로 std::logic_error를 던진다.
ReproSpec design_repro_spec(const std::string& /*symptom*/) {
  throw std::logic_error("TODO-A1");
}

double design_log_policy(double /*max_rate*/) {
  throw std::logic_error("TODO-A4");
}

std::vector<std::pair<double, double>> strengthen_stop_distance_tests() {
  throw std::logic_error("TODO-A6");
}

}  // namespace ch16_adv_observe_cpp
