// Python 원본 대응: ch13_ws/src/ch13_watchdog/test/test_rules_ch13_watchdog.py
// 원본 테스트 4개를 같은 케이스·같은 기대값으로 옮겼다.
#include <map>
#include <stdexcept>
#include <string>
#include <utility>

#include "ch13_watchdog/rules.hpp"
#include "gtest/gtest.h"

// Python test_sensor_topics_are_best_effort
// 원본의 recommend('/scan')[:3] 튜플 슬라이스 대신 필드를 각각 확인한다.
TEST(WatchdogRules, SensorTopicsAreBestEffort)
{
  const auto & scan = ch13_watchdog::recommend("/scan");
  EXPECT_EQ(scan.reliability, "best_effort");
  EXPECT_EQ(scan.durability, "volatile");
  EXPECT_EQ(scan.depth, 5);
  const auto & image = ch13_watchdog::recommend("/image");
  EXPECT_EQ(image.reliability, "best_effort");
  EXPECT_EQ(image.durability, "volatile");
  EXPECT_EQ(image.depth, 5);
}

// Python test_map_is_transient_local
TEST(WatchdogRules, MapIsTransientLocal)
{
  const auto & map = ch13_watchdog::recommend("/map");
  EXPECT_EQ(map.reliability, "reliable");
  EXPECT_EQ(map.durability, "transient_local");
  EXPECT_EQ(map.depth, 1);
  EXPECT_EQ(ch13_watchdog::recommend("/cmd_vel").reliability, "reliable");
}

// Python test_deadline_boundary
TEST(WatchdogRules, DeadlineBoundary)
{
  // 정확히 deadline만큼 지난 것은 아직 초과가 아니다.
  // Python 키워드 인자 deadline_s=0.5 대신 세 번째 위치 인자로 넘긴다.
  EXPECT_FALSE(ch13_watchdog::deadline_missed(10.0, 10.5, 0.5));
  EXPECT_TRUE(ch13_watchdog::deadline_missed(10.0, 10.6, 0.5));
  EXPECT_FALSE(ch13_watchdog::deadline_missed(10.0, 10.2, 0.5));
}

// Python test_check_design
TEST(WatchdogRules, CheckDesign)
{
  std::map<std::string, std::pair<std::string, std::string>> good{
    {"/scan", {"best_effort", "volatile"}},
    {"/map", {"reliable", "transient_local"}},
  };
  EXPECT_TRUE(ch13_watchdog::check_design(good).empty());
  std::map<std::string, std::pair<std::string, std::string>> bad{
    {"/scan", {"reliable", "volatile"}},
    {"/unknown", {"reliable", "volatile"}},
  };
  EXPECT_EQ(ch13_watchdog::check_design(bad).size(), 2u);
  EXPECT_THROW(ch13_watchdog::recommend("/unknown"), std::invalid_argument);
}
