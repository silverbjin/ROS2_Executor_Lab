// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_ops/
//             test/test_rules_ch15_adv_ops.py
#include <gtest/gtest.h>
#include "ch15_adv_ops_cpp/rules.hpp"

using namespace ch15_adv_ops_cpp;

TEST(OpsRules, PerfVerdict)
{
  EXPECT_EQ(perf_verdict(2.0, 0.1, 100, 100).first, "PASS");
  EXPECT_EQ(perf_verdict(1.0, 1.2, 100, 100).first, "HOLD");
  EXPECT_EQ(perf_verdict(2.0, 0.1, 50, 100).first, "FAIL");
}

TEST(OpsRules, BuildMetrics)
{
  const auto m = build_metrics(2.0, 10.0);
  EXPECT_DOUBLE_EQ(m.speedup, 5.0);  // assertAlmostEqual에 대응
  EXPECT_TRUE(m.select_faster);
}

TEST(OpsRules, Diagnose)
{
  EXPECT_EQ(diagnose("PARAM_SET accepted=false"), "PARAM_REJECTED");
  EXPECT_EQ(diagnose("TRANSITION_FAILURE rolled_back=sensor"),
    "TRANSITION_FAILURE");
  EXPECT_EQ(diagnose("WATCHDOG_ALARM stale"), "PROCESS_EXIT");
  EXPECT_EQ(diagnose("RESULT ok=true ALL_ACTIVE"), "HEALTHY");
}

TEST(OpsRules, SmokeVerdict)
{
  EXPECT_EQ(smoke_verdict({"core"}, {"core", "x"}).first, "PASS");
  const auto r = smoke_verdict({"core", "planner"}, {"core"});
  EXPECT_EQ(r.first, "FAIL");
  ASSERT_EQ(r.second.size(), 1u);
  EXPECT_EQ(r.second[0], "planner");
}
