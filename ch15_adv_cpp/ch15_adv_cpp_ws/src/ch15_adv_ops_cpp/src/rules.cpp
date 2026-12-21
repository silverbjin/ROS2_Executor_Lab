// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_ops/
//             ch15_adv_ops/rules.py
#include "ch15_adv_ops_cpp/rules.hpp"

#include <algorithm>
#include <cctype>

namespace ch15_adv_ops_cpp
{
namespace
{
// Python text.lower()에 대응하는 소문자 변환 헬퍼.
std::string to_lower(std::string text)
{
  std::transform(text.begin(), text.end(), text.begin(),
    [](unsigned char c) { return static_cast<char>(std::tolower(c)); });
  return text;
}

// Python의 needle in text 부분 문자열 검사에 대응.
bool contains(const std::string & text, const std::string & needle)
{
  return text.find(needle) != std::string::npos;
}
}  // namespace

std::pair<std::string, double> perf_verdict(double separate_ms,
  double composed_ms, int received, int expected)
{
  if (received < expected * 0.9) { return {"FAIL", 0.0}; }
  if (separate_ms <= 0) { return {"HOLD", 0.0}; }
  const double ratio = composed_ms / separate_ms;
  if (ratio < 0.8) { return {"PASS", ratio}; }
  if (ratio < 1.0) { return {"PASS_WEAK", ratio}; }
  return {"HOLD", ratio};  // 방향이 뒤집히면 환경 변동으로 보고 HOLD
}

BuildMetrics build_metrics(double select_sec, double all_sec)
{
  BuildMetrics m;
  m.select_sec = select_sec;
  m.all_sec = all_sec;
  m.speedup = select_sec > 0 ? all_sec / select_sec : 0.0;
  m.select_faster = select_sec <= all_sec;
  return m;
}

std::string diagnose(const std::string & text)
{
  // 진단 순서 고정: 파라미터 -> 전이 -> 프로세스 -> 노드 부재 -> 정상.
  // [문법] struct 배열로 규칙 표를 표현한다. Python 리스트 of 튜플에 대응.
  struct Rule { const char * code; std::vector<std::string> needles; };
  static const std::vector<Rule> rules = {
    {"PARAM_REJECTED", {"PARAM_SET", "accepted=false"}},
    {"TRANSITION_FAILURE", {"rolled_back"}},
    {"PROCESS_EXIT", {"WATCHDOG_ALARM"}},
    {"PROCESS_EXIT", {"PROCESS_EXIT"}},
    {"NODE_MISSING", {"SMOKE", "verdict=FAIL"}},
  };
  for (const auto & rule : rules) {
    const bool all = std::all_of(rule.needles.begin(), rule.needles.end(),
      [&text](const std::string & n) { return contains(text, n); });
    if (all) {
      // PROCESS_EXIT는 respawn 복구 로그와 구분: 복구됐으면 정상 쪽.
      if (std::string(rule.code) == "PROCESS_EXIT" &&
        contains(to_lower(text), "respawn") &&
        !contains(text, "WATCHDOG_ALARM"))
      {
        continue;
      }
      return rule.code;
    }
  }
  if (contains(text, "ok=true") || contains(text, "verdict=PASS") ||
    contains(text, "ALL_ACTIVE"))
  {
    return "HEALTHY";
  }
  return "UNKNOWN";
}

std::pair<std::string, std::vector<std::string>> smoke_verdict(
  const std::vector<std::string> & expected,
  const std::vector<std::string> & present)
{
  std::vector<std::string> missing;
  for (const auto & name : expected) {
    if (std::find(present.begin(), present.end(), name) == present.end()) {
      missing.push_back(name);
    }
  }
  return {missing.empty() ? "PASS" : "FAIL", missing};
}

}  // namespace ch15_adv_ops_cpp
