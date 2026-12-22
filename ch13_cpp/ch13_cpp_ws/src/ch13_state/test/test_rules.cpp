// Python 원본 대응: ch13_ws/src/ch13_state/test/test_rules_ch13_state.py
// 원본 테스트 4개를 같은 케이스·같은 기대값으로 옮겼다.
#include <stdexcept>
#include <vector>

#include "ch13_state/rules.hpp"
#include "gtest/gtest.h"

// Python test_both_transient_local_receives
TEST(LateJoin, BothTransientLocalReceives)
{
  EXPECT_TRUE(
    ch13_state::late_join_receives("transient_local", "transient_local"));
}

// Python test_volatile_subscriber_misses_old_state
TEST(LateJoin, VolatileSubscriberMissesOldState)
{
  EXPECT_FALSE(
    ch13_state::late_join_receives("transient_local", "volatile"));
}

// Python test_volatile_publisher_keeps_nothing
TEST(LateJoin, VolatilePublisherKeepsNothing)
{
  EXPECT_FALSE(
    ch13_state::late_join_receives("volatile", "transient_local"));
  // 보관 깊이가 0이면 약속만 있고 남긴 메시지가 없다.
  // Python 키워드 인자 depth=0 대신 세 번째 위치 인자로 넘긴다.
  EXPECT_FALSE(ch13_state::late_join_receives(
    "transient_local", "transient_local", 0));
}

// Python test_queue_overflow
TEST(LateJoin, QueueOverflow)
{
  // [문법] std::vector<int>{1, 2, 3, 4}는 Python 리스트 [1, 2, 3, 4]에
  // 해당하는 중괄호 초기화다.
  auto [kept, dropped] =
    ch13_state::queue_model(std::vector<int>{1, 2, 3, 4}, 2);
  EXPECT_EQ(kept, (std::vector<int>{3, 4}));
  EXPECT_EQ(dropped, 2);
  auto [kept_all, dropped_all] = ch13_state::queue_model(
    std::vector<int>{1, 2, 3}, 1, "keep_all");
  EXPECT_EQ(kept_all, (std::vector<int>{1, 2, 3}));
  EXPECT_EQ(dropped_all, 0);
  EXPECT_THROW(
    ch13_state::queue_model(std::vector<int>{1}, 0), std::invalid_argument);
}
