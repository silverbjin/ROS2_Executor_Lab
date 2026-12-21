// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_ops/
//             ch15_adv_ops/diagnose.py
#include <cstdio>
#include <fstream>
#include <map>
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

int main(int argc, char * argv[])
{
  // Python NEXT_STEP dict에 대응하는 상수 표.
  static const std::map<std::string, std::string> NEXT_STEP = {
    {"PARAM_REJECTED", "파라미터 값 범위와 YAML 층을 확인하라"},
    {"TRANSITION_FAILURE", "실패 노드의 configure 조건과 기동 순서를 확인하라"},
    {"PROCESS_EXIT", "종료 사유와 respawn/watchdog 정책을 확인하라"},
    {"NODE_MISSING", "launch 구성 조건과 네임스페이스를 확인하라"},
    {"HEALTHY", "정상 기동 증거를 기록하라"},
    {"UNKNOWN", "ros2 doctor와 노드 상태부터 확인하라"},
  };
  std::ifstream in(arg_value(argc, argv, "--log"));
  std::stringstream buffer;
  buffer << in.rdbuf();
  const std::string cause = ch15_adv_ops_cpp::diagnose(buffer.str());
  std::printf("DIAGNOSIS cause=%s next_step=%s\n", cause.c_str(),
    NEXT_STEP.at(cause).c_str());
  std::fflush(stdout);
  return 0;
}
