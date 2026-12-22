// Python 원본 대응: ch13_adv_ws/src/ch13_adv_ops/test/test_rules_ch13_adv_ops.py
#include <algorithm>
#include <string>
#include <vector>

#include "ch13_adv_ops/rules.hpp"
#include "gtest/gtest.h"

namespace {
bool contains(const std::vector<std::string> & items, const std::string & x)
{
  return std::find(items.begin(), items.end(), x) != items.end();
}
}  // namespace

// [문법] TEST(그룹, 이름) 매크로가 테스트 케이스 하나를 등록한다.
// Python unittest의 test_* 메서드 하나에 해당한다.
TEST(OpsRules, RiskyTable)
{
  auto violations = ch13_adv_ops::review(ch13_adv_ops::risky_table());
  EXPECT_GE(violations.size(), 5u);
  EXPECT_TRUE(contains(violations, "RELIABILITY_MISMATCH:/Camera/Image"));
  EXPECT_TRUE(contains(violations, "DEADLINE_MISSING:/cmd_vel"));
  EXPECT_TRUE(contains(violations, "DURABILITY_MISMATCH:/map"));
}

TEST(OpsRules, FixedTablePasses)
{
  EXPECT_TRUE(ch13_adv_ops::review(ch13_adv_ops::fixed_table()).empty());
}

TEST(OpsRules, EventActions)
{
  for (const char * kind : {"incompatible_qos", "deadline_missed",
    "liveliness_changed", "message_lost"})
  {
    EXPECT_FALSE(ch13_adv_ops::event_action(kind).empty()) << kind;
  }
}
