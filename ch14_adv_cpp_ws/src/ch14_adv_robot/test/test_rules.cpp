// Python 원본 대응: ch14_adv_ws/src/ch14_adv_robot/test/test_rules_ch14_adv_robot.py
#include <algorithm>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>

#include "ch14_adv_robot/rules.hpp"
#include "gtest/gtest.h"

namespace {
std::string read_urdf(const std::string & name)
{
  // URDF_DIR은 CMake가 컴파일 시점에 넣어 주는 매크로다.
  std::ifstream input(std::string(URDF_DIR) + "/" + name);
  std::stringstream buffer;
  buffer << input.rdbuf();
  return buffer.str();
}
}  // namespace

TEST(StandardCheck, GoodUrdfHasNoViolations)
{
  EXPECT_TRUE(
    ch14_adv_robot::check_urdf_text(read_urdf("adv_robot.urdf")).empty());
}

TEST(StandardCheck, ViolationUrdfNamesThreeViolations)
{
  auto violations = ch14_adv_robot::check_urdf_text(
    read_urdf("adv_robot_axis_violation.urdf"));
  std::sort(violations.begin(), violations.end());
  std::vector<std::string> expected{
    "AXIS:lidar_link", "MISSING:camera_link", "NAME:Camera_Link"};
  EXPECT_EQ(violations, expected);
}

TEST(StandardCheck, LeadingSlashNameIsViolation)
{
  std::string text = read_urdf("adv_robot.urdf");
  std::string from = "name=\"lidar_link\"";
  auto pos = text.find(from);
  ASSERT_NE(pos, std::string::npos);
  text.replace(pos, from.size(), "name=\"/lidar_link\"");
  auto violations = ch14_adv_robot::check_urdf_text(text);
  EXPECT_NE(
    std::find(violations.begin(), violations.end(), "NAME:/lidar_link"),
    violations.end());
}
