// Python 원본 대응: ch14_adv_ws/src/ch14_adv_robot/ch14_adv_robot/standard_check.py
// LAB-A1: URDF가 REP-105/103 최소 규칙을 지키는지 점검한다.
// 위반이 없으면 RESULT violations=0 verdict=PASS를 출력한다.
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

#include "ament_index_cpp/get_package_share_directory.hpp"
#include "ch14_adv_robot/common.hpp"
#include "ch14_adv_robot/rules.hpp"

namespace {

// [문법] std::filesystem::path는 Python pathlib.Path에 해당한다.
std::filesystem::path resolve_urdf(const std::string & name)
{
  std::filesystem::path path(name);
  if (std::filesystem::exists(path)) {return path;}
  try {
    auto candidate = std::filesystem::path(
      ament_index_cpp::get_package_share_directory("ch14_adv_robot")) /
      "urdf" / name;
    if (std::filesystem::exists(candidate)) {return candidate;}
  } catch (const std::exception &) {
    // Python판의 except Exception: pass와 같은 의도적 무시.
  }
  return path;
}

}  // namespace

int main(int argc, char ** argv)
{
  auto args = ch14_adv_robot::parse_args(argc, argv);
  std::string urdf = ch14_adv_robot::get_string(args, "urdf", "adv_robot.urdf");
  std::filesystem::path path = resolve_urdf(urdf);
  std::ifstream input(path);
  std::stringstream buffer;
  buffer << input.rdbuf();  // 파일 전체 읽기. Python read_text() 대응
  std::vector<std::string> violations =
    ch14_adv_robot::check_urdf_text(buffer.str());
  for (const auto & violation : violations) {
    std::cout << "VIOLATION " << violation << std::endl;
  }
  std::string verdict = violations.empty() ? "PASS" : "FAIL";
  std::cout << "RESULT urdf=" << path.filename().string()
            << " violations=" << violations.size()
            << " verdict=" << verdict << std::endl;
  return 0;
}
