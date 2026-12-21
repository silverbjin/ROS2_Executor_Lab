// Python 원본 대응: ch13_adv_ws/src/ch13_adv_profile/test/test_rules_ch13_adv_profile.py
// gtest는 Python unittest에 해당하는 C++ 단위 테스트 프레임워크다.
// TEST(그룹, 이름) 매크로가 테스트 케이스 하나를 등록한다.
#include <algorithm>
#include <string>
#include <vector>

#include "ch13_adv_profile/rules.hpp"
#include "gtest/gtest.h"

namespace {
// Python assertIn(item, list) 대응 보조 함수.
bool contains(const std::vector<std::string> & items, const std::string & x)
{
  return std::find(items.begin(), items.end(), x) != items.end();
}
}  // namespace

TEST(ProfileRules, DesignedTablePasses)
{
  EXPECT_TRUE(
    ch13_adv_profile::check_design(
      ch13_adv_profile::designed_table()).empty());
}

TEST(ProfileRules, DefaultTableViolations)
{
  auto violations =
    ch13_adv_profile::check_design(ch13_adv_profile::default_table());
  EXPECT_GE(violations.size(), 4u);
  EXPECT_TRUE(contains(violations, "RELIABILITY:camera"));
  EXPECT_TRUE(contains(violations, "DURABILITY:state"));
  EXPECT_TRUE(contains(violations, "DEADLINE:command"));
}

TEST(ProfileRules, Recommended)
{
  EXPECT_EQ(
    ch13_adv_profile::recommended_profile("camera").reliability,
    "best_effort");
  EXPECT_EQ(
    ch13_adv_profile::recommended_profile("state").durability,
    "transient_local");
  EXPECT_GT(
    ch13_adv_profile::recommended_profile("command").deadline_ms, 0);
}

TEST(ProfileRules, ParseAndSummarize)
{
  auto payload = ch13_adv_profile::parse_payload("seq=7 t=1.5 pad=xx");
  ASSERT_TRUE(payload.seq.has_value());
  ASSERT_TRUE(payload.t.has_value());
  EXPECT_EQ(*payload.seq, 7);
  EXPECT_DOUBLE_EQ(*payload.t, 1.5);
  auto summary = ch13_adv_profile::summarize({10.0, 600.0, 20.0}, 3);
  EXPECT_EQ(summary.stale, 1);
  EXPECT_NEAR(summary.mean_age_ms, 210.0, 1e-9);
}
