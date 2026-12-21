// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_launch/
//             ch15_adv_launch/rules.py
// 대응 관계: CONFIGS/LAYERS/GAIN_RANGE 상수와 함수 4개 -> 같은 이름 C++ 함수.
#pragma once

#include <map>
#include <optional>
#include <set>     // std::set: Python set
#include <string>
#include <utility>
#include <vector>

namespace ch15_adv_launch_cpp
{

// 구성 이름 -> 기대 노드 집합(Python dict[str, set[str]]).
inline const std::map<std::string, std::set<std::string>> CONFIGS = {
  {"minimal", {"/core"}},
  {"full", {"/core", "/sensors/sensor", "/planner"}},
};

// 우선순위: 기본값 < YAML(/**) < YAML(노드 지정) < launch dict < CLI -p
inline const std::vector<std::string> LAYERS = {
  "default", "yaml_wildcard", "yaml_node", "launch", "cli"};

// [문법] constexpr: 컴파일 시점 상수. Python 모듈 상수보다 강한 보장이다.
inline constexpr double GAIN_MIN = 0.0;
inline constexpr double GAIN_MAX = 10.0;

std::set<std::string> expected_nodes(const std::string & config);

// [문법] struct: 필드 묶음. Python dict 반환({"missing":..., "ok":...})을
//        타입 있는 구조체로 바꾼 것이다. 필드 접근은 result.missing.
struct NodeSetCheck
{
  std::vector<std::string> missing;
  std::vector<std::string> extra;
  bool ok = false;
};

NodeSetCheck check_node_set(const std::string & config,
  const std::set<std::string> & observed);

// values: 층 이름 -> 값. 가장 높은 층의 (층, 값)을 돌려준다.
// [문법] optional<pair<...>>: Python의 튜플 또는 None 반환에 대응.
std::optional<std::pair<std::string, double>> resolve_param(
  const std::map<std::string, double> & values);

// [문법] pair<bool, string>: Python (True, "ok") 튜플 반환에 대응.
std::pair<bool, std::string> validate_gain(double value);

std::string recovery_policy(int restarts, double window_sec,
  int max_restarts = 3);  // [문법] 기본 인자: Python max_restarts=3

}  // namespace ch15_adv_launch_cpp
