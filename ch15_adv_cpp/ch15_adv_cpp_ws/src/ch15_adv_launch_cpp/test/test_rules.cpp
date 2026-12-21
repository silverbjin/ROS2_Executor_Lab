// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_launch/
//             test/test_rules_ch15_adv_launch.py
#include <gtest/gtest.h>
#include "ch15_adv_launch_cpp/rules.hpp"

using namespace ch15_adv_launch_cpp;

TEST(LaunchRules, NodeSets)
{
  EXPECT_TRUE(check_node_set("minimal", {"/core"}).ok);
  const auto r = check_node_set("full", {"/core", "/planner"});
  ASSERT_EQ(r.missing.size(), 1u);  // ASSERT: 실패 시 즉시 중단
  EXPECT_EQ(r.missing[0], "/sensors/sensor");
}

TEST(LaunchRules, ParamPrecedence)
{
  std::map<std::string, double> v = {
    {"default", 1.0}, {"yaml_wildcard", 1.5}, {"yaml_node", 2.0},
    {"launch", 2.5}, {"cli", 4.0}};
  auto winner = resolve_param(v);
  ASSERT_TRUE(winner.has_value());
  EXPECT_EQ(winner->first, "cli");
  EXPECT_DOUBLE_EQ(winner->second, 4.0);  // 부동소수 비교 전용 매크로
  v.erase("cli");
  v.erase("launch");
  winner = resolve_param(v);
  ASSERT_TRUE(winner.has_value());
  EXPECT_EQ(winner->first, "yaml_node");
  EXPECT_DOUBLE_EQ(winner->second, 2.0);
}

TEST(LaunchRules, ValidateGain)
{
  EXPECT_TRUE(validate_gain(3.5).first);
  EXPECT_FALSE(validate_gain(99.0).first);
  EXPECT_FALSE(validate_gain(-1.0).first);
}

TEST(LaunchRules, RecoveryPolicy)
{
  EXPECT_EQ(recovery_policy(1, 10), "RESPAWN");
  EXPECT_EQ(recovery_policy(3, 10), "STOP_AND_ALARM");
  EXPECT_EQ(recovery_policy(3, 300), "RESPAWN");
}
