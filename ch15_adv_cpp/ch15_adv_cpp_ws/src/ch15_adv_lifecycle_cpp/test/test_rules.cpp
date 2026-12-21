// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_lifecycle/
//             test/test_rules_ch15_adv_lifecycle.py
#include <gtest/gtest.h>
#include "ch15_adv_lifecycle_cpp/rules.hpp"

using namespace ch15_adv_lifecycle_cpp;  // Python from rules import * 에 대응

TEST(LifecycleRules, StackOrderOk)
{
  // EXPECT_TRUE(벡터.empty()): Python assertEqual(check_order(STACK), [])
  EXPECT_TRUE(check_order(STACK).empty());
}

TEST(LifecycleRules, ReversedOrderViolations)
{
  // [문법] 역방향 반복자로 새 벡터 만들기: Python list(reversed(STACK))
  const std::vector<std::string> reversed(STACK.rbegin(), STACK.rend());
  EXPECT_GE(check_order(reversed).size(), 3u);  // assertGreaterEqual
}

TEST(LifecycleRules, MissingNode)
{
  const std::vector<std::string> partial(
    STACK.begin(), STACK.begin() + 3);  // Python STACK[:3] 슬라이싱
  const auto violations = check_order(partial);
  EXPECT_NE(std::find(violations.begin(), violations.end(),
    "MISSING:controller"), violations.end());  // assertIn
}

TEST(LifecycleRules, RollbackReverse)
{
  const auto plan = rollback_plan({"sensor", "perception"}, {"sensor"});
  EXPECT_EQ(plan[0].first, "deactivate");
  EXPECT_EQ(plan[0].second, "sensor");
  EXPECT_NE(std::find(plan.begin(), plan.end(),
    std::make_pair(std::string("cleanup"), std::string("perception"))),
    plan.end());
}

TEST(LifecycleRules, ShutdownReverseAndClassify)
{
  EXPECT_EQ(shutdown_plan(STACK)[0].second, "controller");
  EXPECT_EQ(classify_states({{"a", "active"}}), "ALL_ACTIVE");
  EXPECT_EQ(classify_states({{"a", "active"}, {"b", "inactive"}}),
    "PARTIAL");
}
