// Python 원본 대응: ch13_adv_ws/src/ch13_adv_discovery/test/test_rules_ch13_adv_discovery.py
#include <algorithm>
#include <string>
#include <vector>

#include "ch13_adv_discovery/rules.hpp"
#include "gtest/gtest.h"

// [문법] TEST(그룹, 이름) 매크로가 테스트 케이스 하나를 등록한다.
// Python unittest의 test_* 메서드 하나에 해당한다.
TEST(DiscoveryRules, ServerAddr)
{
  EXPECT_TRUE(
    ch13_adv_discovery::validate_server_addr("127.0.0.1:11811").first);
  EXPECT_FALSE(ch13_adv_discovery::validate_server_addr("127.0.0.1").first);
  EXPECT_FALSE(
    ch13_adv_discovery::validate_server_addr("127.0.0.1:99999").first);
}

TEST(DiscoveryRules, Domain)
{
  EXPECT_TRUE(ch13_adv_discovery::validate_domain_id(53).first);
  EXPECT_FALSE(ch13_adv_discovery::validate_domain_id(300).first);
  EXPECT_EQ(
    ch13_adv_discovery::validate_domain_id(150).second,
    "warn_port_range");
}

TEST(DiscoveryRules, Namespace)
{
  EXPECT_TRUE(ch13_adv_discovery::validate_namespace("/robot1").first);
  EXPECT_FALSE(ch13_adv_discovery::validate_namespace("robot1").first);
}

TEST(DiscoveryRules, CheckConfigAndEnv)
{
  EXPECT_TRUE(
    ch13_adv_discovery::check_config("127.0.0.1:11811", 53, "/robot1")
    .empty());
  auto violations =
    ch13_adv_discovery::check_config("bad", 53, "/robot1");
  EXPECT_NE(
    std::find(violations.begin(), violations.end(), "SERVER_ADDR"),
    violations.end());
  std::string range;
  for (const auto & entry :
    ch13_adv_discovery::discovery_env("127.0.0.1:11811"))
  {
    if (entry.first == "ROS_AUTOMATIC_DISCOVERY_RANGE") {
      range = entry.second;
    }
  }
  EXPECT_EQ(range, "OFF");
}
