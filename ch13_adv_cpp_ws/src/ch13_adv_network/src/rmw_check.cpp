// Python 원본 대응: ch13_adv_ws/src/ch13_adv_network/ch13_adv_network/rmw_check.py
// 벤더 설정 파일(XML)과 환경변수 매핑 검증 (LAB-A3). ROS 없이 실행 가능.
#include <cstdlib>
#include <filesystem>
#include <iostream>
#include <string>

#include "ament_index_cpp/get_package_share_directory.hpp"
#include "ch13_adv_network/rules.hpp"
#include "ch13_adv_profile/common.hpp"

namespace {

// 설치된 share 디렉터리에서 config를 찾고, 없으면 소스 트리를 본다.
// Python판 config_dir()의 ament_index 조회 + __file__ 기준 폴백 대응.
// [문법] std::filesystem::path는 Python pathlib.Path에 해당한다.
std::filesystem::path config_dir()
{
  try {
    auto candidate = std::filesystem::path(
      ament_index_cpp::get_package_share_directory("ch13_adv_network")) /
      "config";
    if (std::filesystem::exists(candidate)) {
      return candidate;
    }
  } catch (const std::exception &) {
    // Python판의 except Exception: pass와 같은 의도적 무시.
  }
  // __FILE__은 컴파일 시점의 소스 경로다. src/rmw_check.cpp 기준
  // 두 단계 위가 패키지 루트다(Python판 parent.parent와 같은 위치).
  return std::filesystem::path(__FILE__).parent_path().parent_path() /
         "config";
}

}  // namespace

int main(int argc, char ** argv)
{
  auto arg_map = ch13_adv_profile::parse_args(argc, argv);
  std::string config_arg =
    ch13_adv_profile::get_string(arg_map, "config-dir", "");
  std::filesystem::path base =
    config_arg.empty() ? config_dir() : std::filesystem::path(config_arg);

  // [문법] bool 타입을 선언해야 한다. Python True/False는 true/false다.
  bool ok_all = true;
  for (const char * name : {"fastdds_profile.xml", "cyclonedds.xml"}) {
    auto result =
      ch13_adv_network::check_xml_config((base / name).string());
    ok_all = ok_all && result.first;
    std::cout << (result.first ? "CONFIG_OK" : "CONFIG_FAIL")
              << " file=" << name << " root=" << result.second
              << std::endl;
  }
  for (const auto & entry : ch13_adv_network::rmw_config_env()) {
    // Python os.environ.get(env, "(unset)") 대응.
    // [문법] std::getenv는 없으면 nullptr를 돌려준다.
    const char * value = std::getenv(entry.second.c_str());
    std::cout << "RMW_ENV rmw=" << entry.first
              << " env=" << entry.second
              << " value=" << (value ? value : "(unset)") << std::endl;
  }
  std::cout << "RESULT config_ok=" << (ok_all ? "true" : "false")
            << " verdict=" << (ok_all ? "PASS" : "FAIL") << std::endl;
  return 0;
}
