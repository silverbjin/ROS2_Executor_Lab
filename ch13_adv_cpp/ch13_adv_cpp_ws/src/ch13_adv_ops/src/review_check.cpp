// Python 원본 대응: ch13_adv_ws/src/ch13_adv_ops/ch13_adv_ops/review_check.py
// 토픽 설계 리뷰 검사기 (LAB-A8). ROS 없이 실행 가능하다.
#include <iostream>
#include <string>

#include "ch13_adv_ops/rules.hpp"
#include "ch13_adv_profile/common.hpp"

int main(int argc, char ** argv)
{
  auto arg_map = ch13_adv_profile::parse_args(argc, argv);
  std::string variant =
    ch13_adv_profile::get_string(arg_map, "variant", "risky");
  if (variant != "risky" && variant != "fixed") {
    std::cerr << "usage: review_check [--variant risky|fixed]" << std::endl;
    return 2;  // argparse choices 위반 시 종료 코드와 같다
  }
  auto table = variant == "risky" ? ch13_adv_ops::risky_table() :
    ch13_adv_ops::fixed_table();
  // [문법] 범위 기반 for: Python for topic in table: 에 해당한다.
  // const auto& 는 원소를 복사하지 않고 읽기 전용으로 빌려 온다.
  for (const auto & topic : table) {
    std::cout << "TOPIC " << topic.name
              << " pub=" << topic.pub_reliability
              << " sub=" << topic.sub_reliability
              << " history=" << topic.history
              << " depth=" << topic.depth
              << " deadline_ms=" << topic.deadline_ms
              << " durability=" << topic.durability << std::endl;
  }
  auto violations = ch13_adv_ops::review(table);
  for (const auto & violation : violations) {
    std::cout << "VIOLATION " << violation << std::endl;
  }
  std::string verdict = violations.empty() ? "PASS" : "FAIL";
  std::cout << "RESULT variant=" << variant
            << " violations=" << violations.size()
            << " verdict=" << verdict << std::endl;
  return 0;
}
