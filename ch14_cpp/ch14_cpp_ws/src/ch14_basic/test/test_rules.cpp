// Python 원본 대응: ch14_ws/src/ch14_basic/test/test_rules_ch14_basic.py
// gtest는 Python unittest에 해당한다. TEST(그룹, 이름) 매크로가
// 테스트 케이스 하나를 정의하고, EXPECT_*가 assert*에 대응한다.
#include <cmath>

#include "ch14_basic/rules.hpp"
#include "gtest/gtest.h"

TEST(Rules, ContractFixedPose)
{
  // P03 계약 기준 실행: pose (1,2,90도), 전방 2.3m -> (1.00, 4.60)
  ch14_basic::Point2D p = ch14_basic::expected_obstacle_in_map(1.0, 2.0, 90.0);
  EXPECT_NEAR(p.x, 1.00, 1e-6);  // assertAlmostEqual 대응
  EXPECT_NEAR(p.y, 4.60, 1e-6);
}

TEST(Rules, NoRotation)
{
  ch14_basic::Point2D p = ch14_basic::expected_obstacle_in_map(1.0, 2.0, 0.0);
  EXPECT_NEAR(p.x, 3.60, 1e-6);
  EXPECT_NEAR(p.y, 2.00, 1e-6);
}

TEST(Rules, RotationBeforeTranslation)
{
  ch14_basic::Point2D p =
    ch14_basic::apply_transform({1.0, 0.0, M_PI / 2}, {2.3, 0.0});
  EXPECT_NEAR(p.x, 1.0, 1e-6);
  EXPECT_NEAR(p.y, 2.3, 1e-6);
}

TEST(Rules, ComposeChain)
{
  ch14_basic::Transform2D chained =
    ch14_basic::compose({1.0, 2.0, M_PI / 2}, {0.3, 0.0, 0.0});
  EXPECT_NEAR(chained.x, 1.0, 1e-6);
  EXPECT_NEAR(chained.y, 2.3, 1e-6);
  EXPECT_NEAR(chained.yaw, M_PI / 2, 1e-6);
}

TEST(Rules, Tolerance)
{
  EXPECT_TRUE(ch14_basic::within_tolerance({1.01, 4.59}, {1.00, 4.60}));
  EXPECT_FALSE(ch14_basic::within_tolerance({1.10, 4.60}, {1.00, 4.60}));
}
