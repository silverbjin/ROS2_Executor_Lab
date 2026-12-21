// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_launch/
//             ch15_adv_launch/rules.py
#include "ch15_adv_launch_cpp/rules.hpp"

#include <algorithm>

namespace ch15_adv_launch_cpp
{

std::set<std::string> expected_nodes(const std::string & config)
{
  return CONFIGS.at(config);  // 없는 키면 예외. Python KeyError에 대응.
}

NodeSetCheck check_node_set(const std::string & config,
  const std::set<std::string> & observed)
{
  const auto expected = expected_nodes(config);
  NodeSetCheck result;
  // [문법] std::set_difference: Python 집합 차집합(expected - observed).
  //        출력 반복자 back_inserter는 Python list.append 누적에 대응한다.
  std::set_difference(expected.begin(), expected.end(),
    observed.begin(), observed.end(),
    std::back_inserter(result.missing));
  std::set_difference(observed.begin(), observed.end(),
    expected.begin(), expected.end(),
    std::back_inserter(result.extra));
  result.ok = expected == observed;
  return result;
}

std::optional<std::pair<std::string, double>> resolve_param(
  const std::map<std::string, double> & values)
{
  std::optional<std::pair<std::string, double>> winner;
  for (const auto & layer : LAYERS) {
    const auto it = values.find(layer);
    if (it != values.end()) {
      winner = *it;  // map 원소(pair)를 optional에 대입
    }
  }
  return winner;
}

std::pair<bool, std::string> validate_gain(double value)
{
  if (!(GAIN_MIN <= value && value <= GAIN_MAX)) {
    // Python f-string f"gain {value} out of range [{lo}, {hi}]"에 대응.
    // std::to_string은 소수점 6자리로 찍히므로 표시 형식은 다를 수 있다.
    return {false, "gain " + std::to_string(value) + " out of range [" +
      std::to_string(GAIN_MIN) + ", " + std::to_string(GAIN_MAX) + "]"};
  }
  return {true, "ok"};
}

std::string recovery_policy(int restarts, double window_sec, int max_restarts)
{
  if (restarts >= max_restarts && window_sec <= 60) {
    return "STOP_AND_ALARM";
  }
  return "RESPAWN";
}

}  // namespace ch15_adv_launch_cpp
