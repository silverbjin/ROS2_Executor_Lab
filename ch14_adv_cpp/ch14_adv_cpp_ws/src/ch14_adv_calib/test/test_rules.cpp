// Python 원본 대응: ch14_adv_ws/src/ch14_adv_calib/test/test_rules_ch14_adv_calib.py
#include <cmath>

#include "ch14_adv_calib/rules.hpp"
#include "gtest/gtest.h"

TEST(CalibRules, PredictedErrorContract)
{
  EXPECT_NEAR(ch14_adv_calib::predicted_error_m(), 0.300, 1e-3);
}

TEST(CalibRules, InjectedPointMatchesPrediction)
{
  ch14_adv_calib::Point measured{
    0.3 + 10 * std::cos(0.03), 10 * std::sin(0.03)};
  EXPECT_TRUE(ch14_adv_calib::judge_injected(measured));
  EXPECT_NEAR(ch14_adv_calib::point_error_m(measured), 0.300, 1e-3);
}

TEST(CalibRules, CorrectedPointIsNominal)
{
  EXPECT_TRUE(ch14_adv_calib::judge_corrected(
    ch14_adv_calib::nominal_point()));
  EXPECT_FALSE(ch14_adv_calib::judge_corrected({10.30, 0.30}));
}

TEST(CalibRules, CorrectionSign)
{
  double correction =
    ch14_adv_calib::required_correction_rad(10 * std::sin(0.03));
  EXPECT_NEAR(correction, -0.03, 1e-3);
}
