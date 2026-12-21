// =====================================================================
// CH16 심화 C++판 — rules.cpp (판정 로직 구현)
// Python 원본: docs/ch16/ADV/R01/ch16_adv_ws/src/ch16_adv_observe/ch16_adv_observe/rules.py
// =====================================================================
#include "ch16_adv_observe_cpp/rules.hpp"

#include <algorithm>  // std::max_element
#include <cmath>
#include <numeric>  // std::accumulate (Python sum 대응)
#include <stdexcept>

namespace ch16_adv_observe_cpp {

std::vector<std::string> validate_repro_spec(const ReproSpec& spec) {
  std::vector<std::string> missing;
  // [문법] 범위 기반 for: for (const auto& key : 컨테이너) —
  // Python for key in REPRO_REQUIRED: 대응. auto는 타입 추론이다.
  for (const char* key : kReproRequired) {
    // [문법] map::find는 키가 없으면 end() 반복자를 돌려준다.
    // Python spec.get(key)가 None을 돌려주는 것 대응.
    auto it = spec.find(key);
    bool empty = true;
    if (it != spec.end()) {
      // [문법] std::visit: variant 안의 실제 타입별로 분기한다.
      // Python isinstance(value, (str, list)) and len(value)==0 대응.
      empty = std::visit([](const auto& v) { return v.empty(); }, it->second);
    }
    if (empty) {
      missing.emplace_back(key);  // push_back과 비슷하나 제자리 생성.
    }
  }
  return missing;
}

bool regression_verdict(int received, int min_count) {
  return received >= min_count;
}

bool log_policy_ok(int info_lines, double seconds, double max_rate,
                   bool error_present) {
  if (seconds <= 0.0) {
    throw std::invalid_argument("seconds must be positive");
  }
  // [문법] int/double 나눗셈은 double로 승격된다. Python / 와 같다.
  return error_present && (info_lines / seconds) <= max_rate;
}

JitterStats jitter_stats(const std::vector<double>& intervals) {
  if (intervals.empty()) {
    throw std::invalid_argument("intervals must not be empty");
  }
  const double sum =
      std::accumulate(intervals.begin(), intervals.end(), 0.0);
  const double mean = sum / static_cast<double>(intervals.size());
  // [문법] 반복자(iterator): 컨테이너 원소를 가리키는 객체.
  // begin()/end() 구간을 알고리즘에 넘기는 것이 C++ 관례다.
  const double max = *std::max_element(intervals.begin(), intervals.end());
  double stdev = 0.0;
  if (intervals.size() > 1) {
    double sq = 0.0;
    for (double x : intervals) {
      sq += (x - mean) * (x - mean);
    }
    // Python statistics.pstdev(모표준편차)와 같은 식이다.
    stdev = std::sqrt(sq / static_cast<double>(intervals.size()));
  }
  return JitterStats{intervals.size(), mean, max, stdev};
}

bool timing_anomaly(const std::vector<double>& intervals,
                    double nominal_period, double factor) {
  return jitter_stats(intervals).max > nominal_period * factor;
}

double compute_stop_distance(double v, double decel) {
  if (!std::isfinite(v) || !std::isfinite(decel)) {
    throw std::invalid_argument("non-finite input");
  }
  if (v < 0.0 || decel <= 0.0) {
    throw std::invalid_argument("v must be >= 0 and decel > 0");
  }
  return v * v / (2.0 * decel);
}

}  // namespace ch16_adv_observe_cpp
