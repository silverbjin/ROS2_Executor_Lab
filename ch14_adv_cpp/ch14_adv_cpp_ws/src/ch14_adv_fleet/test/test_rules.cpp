// Python 원본 대응: ch14_adv_ws/src/ch14_adv_fleet/test/test_rules_ch14_adv_fleet.py
#include "ch14_adv_fleet/rules.hpp"
#include "gtest/gtest.h"

TEST(FleetRules, FrameNamePrefix)
{
  EXPECT_EQ(ch14_adv_fleet::frame_name("robot1", "base_link"),
    "robot1/base_link");
  EXPECT_EQ(ch14_adv_fleet::frame_name("/robot2/", "lidar_link"),
    "robot2/lidar_link");
  EXPECT_EQ(ch14_adv_fleet::frame_name("", "base_link"), "base_link");
}

TEST(FleetRules, StampYawErrorContract)
{
  EXPECT_NEAR(ch14_adv_fleet::stamp_yaw_error_rad(), 0.20, 1e-6);
}

TEST(FleetRules, JudgeYawDiff)
{
  EXPECT_TRUE(ch14_adv_fleet::judge_yaw_diff(0.20));
  EXPECT_TRUE(ch14_adv_fleet::judge_yaw_diff(0.15));
  EXPECT_FALSE(ch14_adv_fleet::judge_yaw_diff(0.0));
}
