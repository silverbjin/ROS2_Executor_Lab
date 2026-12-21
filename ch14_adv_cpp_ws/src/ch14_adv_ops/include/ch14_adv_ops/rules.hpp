// Python 원본 대응: ch14_adv_ws/src/ch14_adv_ops/ch14_adv_ops/rules.py
// LAB-A7/A8 판정 로직. ROS 없이 시험한다.
// 운영 기준: 동적 변환 발행 주기 5 Hz 이상, 최신 변환 나이 0.5 s 이하,
// map->odom->base_link 체인 연결. 재시도는 지수 백오프를 쓴다.
#pragma once

#include <algorithm>
#include <set>
#include <string>
#include <utility>
#include <vector>

namespace ch14_adv_ops {

inline constexpr double kMinRateHz = 5.0;
inline constexpr double kMaxAgeS = 0.5;
inline constexpr double kBackoffBaseS = 0.5;
inline constexpr double kBackoffCapS = 4.0;

// 시도 사이 대기 시간 목록. max_attempts=4이면 {0.5, 1.0, 2.0}.
inline std::vector<double> backoff_delays(
  int max_attempts, double base_s = kBackoffBaseS, double cap_s = kBackoffCapS)
{
  std::vector<double> delays;
  double delay = base_s;
  for (int i = 0; i < std::max(0, max_attempts - 1); ++i) {
    delays.push_back(std::min(delay, cap_s));
    delay *= 2.0;
  }
  return delays;
}

// [문법] struct 반환으로 Python 튜플 반환 (통과 여부, 사유 목록)을 표현한다.
struct HealthVerdict {
  bool ok;
  std::vector<std::string> reasons;
};

inline HealthVerdict health_verdict(
  double rate_hz, double age_s, bool chain_ok_value,
  double min_rate_hz = kMinRateHz, double max_age_s = kMaxAgeS)
{
  std::vector<std::string> reasons;
  if (rate_hz < min_rate_hz) {reasons.push_back("rate");}
  if (age_s > max_age_s) {reasons.push_back("age");}
  if (!chain_ok_value) {reasons.push_back("chain");}
  return {reasons.empty(), reasons};
}

// 체인 인접 쌍이 모두 존재하는지. present_edges는 (부모, 자식) 집합.
// [문법] std::set<std::pair<...>>는 Python set of tuple에 해당한다.
inline bool chain_ok(
  const std::set<std::pair<std::string, std::string>> & present_edges,
  const std::vector<std::string> & chain = {"map", "odom", "base_link"})
{
  for (std::size_t i = 0; i + 1 < chain.size(); ++i) {
    if (present_edges.count({chain[i], chain[i + 1]}) == 0) {
      return false;
    }
  }
  return true;
}

}  // namespace ch14_adv_ops
