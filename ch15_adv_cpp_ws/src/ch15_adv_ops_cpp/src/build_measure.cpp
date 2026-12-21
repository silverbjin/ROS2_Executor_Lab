// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_ops/
//             ch15_adv_ops/build_measure.py
// 대응 관계: subprocess.run -> std::system, pathlib 존재 검사 ->
//            std::filesystem::exists. 판정식·출력 계약 동일.
// 주의: C++판 워크스페이스 패키지 이름(ch15_adv_ops_cpp 등)에 맞춰
//       기본 패키지와 산출물 경로를 C++판 기준으로 바꿨다.
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <filesystem>  // [문법] std::filesystem: Python pathlib에 대응(C++17)
#include <string>
#include <utility>
#include <vector>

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
// Python timed()에 대응: 명령 실행 시간과 종료 코드를 돌려준다.
std::pair<double, int> timed(const std::string & cmd)
{
  const auto start = std::chrono::steady_clock::now();
  const int rc = std::system(cmd.c_str());
  const double sec = std::chrono::duration<double>(
    std::chrono::steady_clock::now() - start).count();
  // std::system 반환값에서 종료 코드를 꺼낸다(Python returncode).
  return {sec, WIFEXITED(rc) ? WEXITSTATUS(rc) : 1};
}
}  // namespace

int main(int argc, char * argv[])
{
  namespace fs = std::filesystem;  // [문법] 네임스페이스 별칭
  const fs::path ws = fs::absolute(arg_value(argc, argv, "--ws", "."));
  const std::string package =
    arg_value(argc, argv, "--package", "ch15_adv_ops_cpp");
  const std::string cd = "cd '" + ws.string() + "' && ";
  const auto [select_sec, rc1] = timed(cd +
    "colcon build --symlink-install --packages-select " + package +
    " > /dev/null 2>&1");
  const auto [all_sec, rc2] = timed(cd +
    "colcon build --symlink-install > /dev/null 2>&1");
  const std::vector<fs::path> artifacts = {
    ws / "install/ch15_adv_ops_cpp/lib/ch15_adv_ops_cpp/smoke_check",
    ws / "install/ch15_adv_perf/lib/ch15_adv_perf/perf_pub_node",
    ws / "install/ch15_adv_lifecycle_cpp/lib/ch15_adv_lifecycle_cpp/"
         "lifecycle_manager",
  };
  bool artifacts_ok = true;
  for (const auto & path : artifacts) {
    artifacts_ok = fs::exists(path) && artifacts_ok;
  }
  const auto m = ch15_adv_ops_cpp::build_metrics(select_sec, all_sec);
  const bool ok = rc1 == 0 && rc2 == 0 && artifacts_ok && m.select_faster;
  std::printf(
    "RESULT build select_sec=%.2f all_sec=%.2f speedup=%.2f "
    "artifacts_ok=%s verdict=%s\n",
    select_sec, all_sec, m.speedup, artifacts_ok ? "true" : "false",
    ok ? "PASS" : "FAIL");
  std::fflush(stdout);
  return ok ? 0 : 2;
}
