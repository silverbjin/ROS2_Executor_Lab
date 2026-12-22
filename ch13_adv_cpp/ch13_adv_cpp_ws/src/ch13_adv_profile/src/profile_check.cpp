// Python 원본 대응: ch13_adv_ws/src/ch13_adv_profile/ch13_adv_profile/profile_check.py
// 프로파일 설계표 검사기 (LAB-A1). ROS 없이 실행 가능하다.
#include <iostream>
#include <string>

#include "ch13_adv_profile/common.hpp"
#include "ch13_adv_profile/rules.hpp"

int main(int argc, char ** argv)
{
  auto arg_map = ch13_adv_profile::parse_args(argc, argv);
  std::string variant =
    ch13_adv_profile::get_string(arg_map, "variant", "designed");
  if (variant != "designed" && variant != "default") {
    std::cerr << "usage: profile_check [--variant designed|default]"
              << std::endl;
    return 2;  // argparse choices 위반 시 종료 코드와 같다
  }
  // [문법] 삼항 연산자 조건 ? A : B 는 Python의 A if 조건 else B 다.
  auto table = variant == "designed" ?
    ch13_adv_profile::designed_table() :
    ch13_adv_profile::default_table();
  for (const auto & row : table) {
    const auto & profile = row.second;
    std::cout << "PROFILE " << row.first
              << " reliability=" << profile.reliability
              << " durability=" << profile.durability
              << " depth=" << profile.depth
              << " deadline_ms=" << profile.deadline_ms << std::endl;
  }
  auto violations = ch13_adv_profile::check_design(table);
  for (const auto & violation : violations) {
    std::cout << "VIOLATION " << violation << std::endl;
  }
  std::string verdict = violations.empty() ? "PASS" : "FAIL";
  std::cout << "RESULT variant=" << variant
            << " violations=" << violations.size()
            << " verdict=" << verdict << std::endl;
  return 0;
}
