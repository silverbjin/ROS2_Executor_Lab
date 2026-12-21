// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_ops/
//             ch15_adv_ops/rules.py
// 대응 관계: perf_verdict/build_metrics/diagnose/smoke_verdict -> 같은 이름 함수.
#pragma once

#include <string>
#include <utility>
#include <vector>

namespace ch15_adv_ops_cpp
{

// 방향·비율 판정: (판정, 비율) 쌍 반환. Python 튜플 반환에 대응.
std::pair<std::string, double> perf_verdict(double separate_ms,
  double composed_ms, int received, int expected);

// [문법] struct 반환: Python dict {"speedup":..., "select_faster":...}에 대응.
struct BuildMetrics
{
  double select_sec = 0.0;
  double all_sec = 0.0;
  double speedup = 0.0;
  bool select_faster = false;
};

BuildMetrics build_metrics(double select_sec, double all_sec);

// 로그 텍스트에서 원인 코드를 지목한다.
std::string diagnose(const std::string & text);

// (판정, 누락 목록) 쌍 반환.
std::pair<std::string, std::vector<std::string>> smoke_verdict(
  const std::vector<std::string> & expected,
  const std::vector<std::string> & present);

}  // namespace ch15_adv_ops_cpp
