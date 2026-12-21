// Python 원본: docs/ch15/P04/R01/ch15_ws/src/ch15_basic/test/test_rules.py
// 대응 관계: unittest.TestCase 메서드 6개 -> TEST() 케이스 6개.
//
// [문법] #include <gtest/gtest.h>: GoogleTest 프레임워크.
//        Python import unittest에 대응한다.
#include <gtest/gtest.h>
#include "ch15_basic_cpp/rules.hpp"

// [문법] using 선언: 긴 네임스페이스 접두사를 생략한다.
//        Python의 from ch15_basic.rules import absolute_topic 과 같은 역할.
using ch15_basic_cpp::absolute_topic;
using ch15_basic_cpp::publish_allowed;
using ch15_basic_cpp::valid_transition;

// [문법] TEST(스위트, 이름) 매크로: 테스트 함수 하나를 등록한다.
//        Python def test_... 메서드에 대응한다.
TEST(Rules, AbsoluteTopicNoNamespace)
{
  // EXPECT_EQ(a, b): Python assertEqual(a, b)에 대응. 실패해도 계속 진행.
  EXPECT_EQ(absolute_topic("", "chatter"), "/chatter");
}

TEST(Rules, AbsoluteTopicNamespace)
{
  EXPECT_EQ(absolute_topic("robot1", "chatter"), "/robot1/chatter");
}

TEST(Rules, AbsoluteTopicStripsSlashes)
{
  EXPECT_EQ(absolute_topic("/robot2/", "/chatter"), "/robot2/chatter");
}

TEST(Rules, PublishOnlyActive)
{
  // EXPECT_TRUE/FALSE: assertTrue/assertFalse에 대응.
  EXPECT_TRUE(publish_allowed("active"));
  EXPECT_FALSE(publish_allowed("inactive"));
  EXPECT_FALSE(publish_allowed("unconfigured"));
}

TEST(Rules, ValidTransitions)
{
  // optional 비교: 값이 든 optional은 값과 직접 비교할 수 있다.
  EXPECT_EQ(valid_transition("unconfigured", "configure"), "inactive");
  EXPECT_EQ(valid_transition("inactive", "activate"), "active");
  EXPECT_EQ(valid_transition("active", "deactivate"), "inactive");
  EXPECT_EQ(valid_transition("inactive", "cleanup"), "unconfigured");
}

TEST(Rules, InvalidTransition)
{
  // has_value(): Python의 "is not None" 검사에 대응.
  EXPECT_FALSE(valid_transition("unconfigured", "activate").has_value());
}
