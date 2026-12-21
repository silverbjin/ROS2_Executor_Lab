// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_ops/
//             ch15_adv_ops/perf_check.py
// 대응 관계: re.search 정규식 -> std::regex, pathlib 읽기 -> std::ifstream.
#include <algorithm>
#include <cstdio>
#include <fstream>
#include <optional>
#include <regex>     // [문법] std::regex: Python re 모듈에 대응
#include <sstream>
#include <string>

#include "ch15_adv_ops_cpp/rules.hpp"

namespace
{
// [문법] 수동 인자 파싱 헬퍼: Python argparse의 --이름 값 형태만 처리한다.
std::string arg_value(int argc, char * argv[], const std::string & name,
  const std::string & fallback = "")
{
  for (int i = 1; i + 1 < argc; ++i) {
    if (name == argv[i]) { return argv[i + 1]; }
  }
  return fallback;
}
}  // namespace

namespace
{
struct PerfResult
{
  int received = 0;
  double mean = 0.0;
  double p95 = 0.0;
  double tput = 0.0;
};

std::optional<PerfResult> parse(const std::string & path)
{
  std::ifstream in(path);  // Python pathlib.Path.read_text에 대응
  if (!in) { return std::nullopt; }
  std::stringstream buffer;
  buffer << in.rdbuf();
  const std::string text = buffer.str();
  // [문법] 원시 문자열 R"(...)": 이스케이프를 그대로 쓰는 리터럴.
  //        Python r"..." raw string에 대응한다.
  static const std::regex pattern(
    R"(RESULT perf received=(\d+) mean_latency_ms=([0-9.]+) )"
    R"(p95_latency_ms=([0-9.]+).*throughput_msg_sec=([0-9.]+))");
  std::smatch match;  // Python match 객체에 대응
  if (!std::regex_search(text, match, pattern)) { return std::nullopt; }
  PerfResult r;
  r.received = std::stoi(match[1].str());   // int(group) 변환
  r.mean = std::stod(match[2].str());       // float(group) 변환
  r.p95 = std::stod(match[3].str());
  r.tput = std::stod(match[4].str());
  return r;
}
}  // namespace

int main(int argc, char * argv[])
{
  const auto sep = parse(arg_value(argc, argv, "--separate"));
  const auto comp = parse(arg_value(argc, argv, "--composed"));
  const int expected = std::stoi(arg_value(argc, argv, "--expected", "0"));
  const std::string label = arg_value(argc, argv, "--label", "large");
  if (!sep.has_value() || !comp.has_value()) {
    std::printf("PERF label=%s verdict=FAIL reason=missing_result\n",
      label.c_str());
    return 2;
  }
  const auto [verdict, ratio] = ch15_adv_ops_cpp::perf_verdict(
    sep->mean, comp->mean, std::min(sep->received, comp->received),
    expected);
  std::printf(
    "PERF label=%s verdict=%s ratio=%.3f separate_mean_ms=%g "
    "composed_mean_ms=%g separate_p95_ms=%g composed_p95_ms=%g "
    "separate_tput=%g composed_tput=%g received_separate=%d "
    "received_composed=%d\n",
    label.c_str(), verdict.c_str(), ratio, sep->mean, comp->mean,
    sep->p95, comp->p95, sep->tput, comp->tput, sep->received,
    comp->received);
  std::fflush(stdout);
  return (verdict == "PASS" || verdict == "PASS_WEAK") ? 0 : 2;
}
