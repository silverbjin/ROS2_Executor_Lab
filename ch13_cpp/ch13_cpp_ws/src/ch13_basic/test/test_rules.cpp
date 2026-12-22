// Python 원본 대응: ch13_ws/src/ch13_basic/test/test_rules_ch13_basic.py
// gtest는 Python unittest에 해당한다. TEST(그룹, 이름) 매크로가
// 테스트 케이스 하나를 정의하고, EXPECT_*가 assert*에 대응한다.
// 원본 테스트 4개를 같은 케이스·같은 기대값으로 옮겼다.
#include <stdexcept>
#include <string>

#include "ch13_basic/rules.hpp"
#include "gtest/gtest.h"

// Python test_reliable_pub_accepts_both
TEST(Compatibility, ReliablePubAcceptsBoth)
{
  ch13_basic::Profile pub("reliable");
  // [문법] 구조적 바인딩 auto [ok, reason]은 Python 튜플 언패킹
  // ok, reason = compatible(...)에 해당한다.
  auto [ok_reliable, reason_reliable] =
    ch13_basic::compatible(pub, ch13_basic::Profile("reliable"));
  EXPECT_TRUE(ok_reliable);               // assertTrue 대응
  EXPECT_EQ(reason_reliable, "OK");       // assertEqual 대응
  auto [ok_best_effort, reason_best_effort] =
    ch13_basic::compatible(pub, ch13_basic::Profile("best_effort"));
  EXPECT_TRUE(ok_best_effort);
  EXPECT_EQ(reason_best_effort, "OK");
}

// Python test_best_effort_pub_rejects_reliable_sub
TEST(Compatibility, BestEffortPubRejectsReliableSub)
{
  // 센서 발행 + 기본값 구독이라는 가장 흔한 실수가 이 조합이다.
  ch13_basic::Profile pub("best_effort");
  auto [ok_reliable, reason_reliable] =
    ch13_basic::compatible(pub, ch13_basic::Profile("reliable"));
  EXPECT_FALSE(ok_reliable);
  EXPECT_EQ(reason_reliable, "RELIABILITY");
  auto [ok_best_effort, reason_best_effort] =
    ch13_basic::compatible(pub, ch13_basic::Profile("best_effort"));
  EXPECT_TRUE(ok_best_effort);
  EXPECT_EQ(reason_best_effort, "OK");
}

// Python test_durability_requirement
TEST(Compatibility, DurabilityRequirement)
{
  ch13_basic::Profile volatile_pub("reliable", "volatile");
  ch13_basic::Profile latched_sub("reliable", "transient_local");
  auto [ok_volatile, reason_volatile] =
    ch13_basic::compatible(volatile_pub, latched_sub);
  EXPECT_FALSE(ok_volatile);
  EXPECT_EQ(reason_volatile, "DURABILITY");
  ch13_basic::Profile latched_pub("reliable", "transient_local");
  auto [ok_latched, reason_latched] =
    ch13_basic::compatible(latched_pub, latched_sub);
  EXPECT_TRUE(ok_latched);
  EXPECT_EQ(reason_latched, "OK");
  auto [ok_default, reason_default] =
    ch13_basic::compatible(latched_pub, ch13_basic::Profile("reliable"));
  EXPECT_TRUE(ok_default);
  EXPECT_EQ(reason_default, "OK");
}

// Python test_unknown_policy_and_summary
TEST(Compatibility, UnknownPolicyAndSummary)
{
  // EXPECT_THROW는 assertRaises(ValueError) 대응이다.
  EXPECT_THROW(ch13_basic::Profile("sometimes"), std::invalid_argument);
  EXPECT_EQ(ch13_basic::scan_summary(1), "scan seq=1 min_range=0.85m");
}
