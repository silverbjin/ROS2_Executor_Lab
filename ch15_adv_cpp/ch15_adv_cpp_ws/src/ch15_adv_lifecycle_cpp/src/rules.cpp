// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_lifecycle/
//             ch15_adv_lifecycle/rules.py
#include "ch15_adv_lifecycle_cpp/rules.hpp"

#include <algorithm>  // std::find, std::all_of: Python 내장 함수들에 대응
#include <set>        // std::set: Python set

namespace ch15_adv_lifecycle_cpp
{

std::vector<std::string> check_order(
  const std::vector<std::string> & order)
{
  std::vector<std::string> violations;
  std::set<std::string> seen;
  // [문법] 범위 기반 for: for (const auto & node : order)
  //        Python for node in order: 에 대응한다. const &는 복사 없는 읽기.
  for (const auto & node : order) {
    const auto it = DEPENDS.find(node);
    if (it != DEPENDS.end()) {
      for (const auto & dep : it->second) {
        // set.count: Python의 dep not in seen 검사에 대응.
        if (seen.count(dep) == 0) {
          violations.push_back("ORDER:" + node + "_before_" + dep);
        }
      }
    }
    seen.insert(node);  // Python seen.add(node)
  }
  for (const auto & node : STACK) {
    if (seen.count(node) == 0) {
      violations.push_back("MISSING:" + node);
    }
  }
  return violations;
}

std::vector<std::pair<std::string, std::string>> rollback_plan(
  const std::vector<std::string> & configured,
  const std::vector<std::string> & activated)
{
  std::vector<std::pair<std::string, std::string>> plan;
  // [문법] 역방향 반복자 rbegin/rend: Python reversed(list)에 대응.
  for (auto it = activated.rbegin(); it != activated.rend(); ++it) {
    plan.emplace_back("deactivate", *it);  // *it: 반복자가 가리키는 값
  }
  for (auto it = configured.rbegin(); it != configured.rend(); ++it) {
    // std::find: Python의 x not in list 검사에 대응.
    if (std::find(activated.begin(), activated.end(), *it) ==
      activated.end())
    {
      plan.emplace_back("cleanup", *it);
    }
  }
  for (auto it = activated.rbegin(); it != activated.rend(); ++it) {
    plan.emplace_back("cleanup", *it);
  }
  return plan;
}

std::vector<std::pair<std::string, std::string>> shutdown_plan(
  const std::vector<std::string> & order)
{
  std::vector<std::pair<std::string, std::string>> plan;
  for (auto it = order.rbegin(); it != order.rend(); ++it) {
    plan.emplace_back("deactivate", *it);
  }
  for (auto it = order.rbegin(); it != order.rend(); ++it) {
    plan.emplace_back("cleanup", *it);
  }
  return plan;
}

std::string classify_states(
  const std::map<std::string, std::string> & states)
{
  // [문법] std::all_of + 람다: Python all(s == "active" for s in ...)에 대응.
  //        람다 캡처 [&]는 바깥 변수를 참조로 빌려 쓴다는 뜻이다.
  const bool all_active = std::all_of(states.begin(), states.end(),
    [](const auto & kv) { return kv.second == "active"; });
  if (all_active) { return "ALL_ACTIVE"; }
  const bool all_unconfigured = std::all_of(states.begin(), states.end(),
    [](const auto & kv) { return kv.second == "unconfigured"; });
  if (all_unconfigured) { return "ALL_UNCONFIGURED"; }
  return "PARTIAL";
}

}  // namespace ch15_adv_lifecycle_cpp
