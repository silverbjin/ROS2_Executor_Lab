// Python 원본 대응: ch14_adv_ws/src/ch14_adv_ops/test/test_rules_ch14_adv_ops.py
#include <algorithm>
#include <set>
#include <string>
#include <utility>
#include <vector>

#include "ch14_adv_ops/rules.hpp"
#include "gtest/gtest.h"

TEST(OpsRules, BackoffSchedule)
{
  EXPECT_EQ(
    ch14_adv_ops::backoff_delays(4),
    std::vector<double>({0.5, 1.0, 2.0}));
  EXPECT_EQ(
    ch14_adv_ops::backoff_delays(8),
    std::vector<double>({0.5, 1.0, 2.0, 4.0, 4.0, 4.0, 4.0}));
  EXPECT_TRUE(ch14_adv_ops::backoff_delays(1).empty());
}

TEST(OpsRules, HealthPass)
{
  auto verdict = ch14_adv_ops::health_verdict(10.0, 0.1, true);
  EXPECT_TRUE(verdict.ok);
  EXPECT_TRUE(verdict.reasons.empty());
}

TEST(OpsRules, HealthRateFailure)
{
  auto verdict = ch14_adv_ops::health_verdict(1.0, 0.1, true);
  EXPECT_FALSE(verdict.ok);
  EXPECT_EQ(verdict.reasons, std::vector<std::string>({"rate"}));
}

TEST(OpsRules, HealthChainAndAgeFailure)
{
  auto verdict = ch14_adv_ops::health_verdict(10.0, 2.0, false);
  EXPECT_FALSE(verdict.ok);
  auto reasons = verdict.reasons;
  std::sort(reasons.begin(), reasons.end());
  EXPECT_EQ(reasons, std::vector<std::string>({"age", "chain"}));
}

TEST(OpsRules, ChainOk)
{
  std::set<std::pair<std::string, std::string>> edges{
    {"map", "odom"}, {"odom", "base_link"}};
  EXPECT_TRUE(ch14_adv_ops::chain_ok(edges));
  EXPECT_FALSE(ch14_adv_ops::chain_ok({{"odom", "base_link"}}));
}
