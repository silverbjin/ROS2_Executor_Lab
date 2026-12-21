// Python 원본 대응: ch14_ws/src/ch14_time/test/test_rules_ch14_time.py
#include "ch14_time/rules.hpp"
#include "gtest/gtest.h"

TEST(Rules, ExpectedDiff)
{
  EXPECT_NEAR(ch14_time::expected_diff(), 1.0, 1e-9);
}

TEST(Rules, JudgePassNearExpected)
{
  EXPECT_TRUE(ch14_time::judge_diff(0.95));
  EXPECT_TRUE(ch14_time::judge_diff(1.20));
}

TEST(Rules, JudgeFailWhenPastReplacedByNow)
{
  EXPECT_FALSE(ch14_time::judge_diff(0.0));
  EXPECT_FALSE(ch14_time::judge_diff(0.1));
}
