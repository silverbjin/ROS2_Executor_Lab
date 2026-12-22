// Python 원본 대응: ch13_adv_ws/src/ch13_adv_network/test/test_rules_ch13_adv_network.py
#include <string>
#include <vector>

#include "ch13_adv_network/rules.hpp"
#include "gtest/gtest.h"

// [문법] TEST(그룹, 이름) 매크로가 테스트 케이스 하나를 등록한다.
// Python unittest의 test_* 메서드 하나에 해당한다.
TEST(NetworkRules, DropDeterministic)
{
  std::vector<bool> first;
  std::vector<bool> second;
  for (int seq = 1; seq <= 10; ++seq) {
    first.push_back(ch13_adv_network::deterministic_drop(seq, 30));
    second.push_back(ch13_adv_network::deterministic_drop(seq, 30));
  }
  EXPECT_EQ(first, second);
  for (int seq = 1; seq <= 100; ++seq) {
    EXPECT_FALSE(ch13_adv_network::deterministic_drop(seq, 0));
  }
}

TEST(NetworkRules, ExpectedReceived)
{
  EXPECT_EQ(ch13_adv_network::expected_received(100, 0), 100);
  EXPECT_EQ(ch13_adv_network::expected_received(100, 30, true), 100);
  long long got = ch13_adv_network::expected_received(100, 30);
  EXPECT_GE(got, 55);
  EXPECT_LE(got, 85);
}

TEST(NetworkRules, RmwEnvMap)
{
  // Python dict 조회 RMW_CONFIG_ENV["rmw_fastrtps_cpp"] 대응.
  std::string fastdds_env;
  std::string cyclone_env;
  for (const auto & entry : ch13_adv_network::rmw_config_env()) {
    if (entry.first == "rmw_fastrtps_cpp") {
      fastdds_env = entry.second;
    }
    if (entry.first == "rmw_cyclonedds_cpp") {
      cyclone_env = entry.second;
    }
  }
  EXPECT_EQ(fastdds_env, "FASTDDS_DEFAULT_PROFILES_FILE");
  EXPECT_EQ(cyclone_env, "CYCLONEDDS_URI");
}

TEST(NetworkRules, ConfigXml)
{
  // CONFIG_DIR은 CMake가 컴파일 시점에 넣어 주는 매크로다.
  for (const char * name : {"fastdds_profile.xml", "cyclonedds.xml"}) {
    auto result = ch13_adv_network::check_xml_config(
      std::string(CONFIG_DIR) + "/" + name);
    EXPECT_TRUE(result.first) << name;
  }
}
