// Python 원본 대응: ch13_adv_ws/src/ch13_adv_discovery/ch13_adv_discovery/discovery_check.py
// Discovery Server·도메인·네임스페이스 설정 검증 (LAB-A4/A5).
#include <iostream>
#include <string>

#include "ch13_adv_discovery/common.hpp"
#include "ch13_adv_discovery/rules.hpp"

int main(int argc, char ** argv)
{
  auto arg_map = ch13_adv_discovery::parse_args(argc, argv);
  std::string server =
    ch13_adv_discovery::get_string(arg_map, "server", "127.0.0.1:11811");
  int domain = ch13_adv_discovery::get_int(arg_map, "domain", 53);
  std::string ns =
    ch13_adv_discovery::get_string(arg_map, "namespace", "/robot1");

  // [문법] auto는 컴파일러가 반환 타입을 추론하게 한다.
  auto violations = ch13_adv_discovery::check_config(server, domain, ns);
  for (const auto & violation : violations) {
    std::cout << "VIOLATION " << violation << std::endl;
  }
  for (const auto & entry : ch13_adv_discovery::discovery_env(server)) {
    std::cout << "ENV " << entry.first << "=" << entry.second << std::endl;
  }
  std::string verdict = violations.empty() ? "PASS" : "FAIL";
  std::cout << "RESULT server=" << server << " domain=" << domain
            << " namespace=" << ns
            << " violations=" << violations.size()
            << " verdict=" << verdict << std::endl;
  return 0;
}
