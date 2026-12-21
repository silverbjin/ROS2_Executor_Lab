// =====================================================================
// CH16 심화 C++판 — exercise.hpp (학생 TODO 스텁 선언)
// Python 원본: docs/ch16/ADV/R01/ch16_adv_ws/src/ch16_adv_observe/ch16_adv_observe/exercise.py
// 완성본은 강사용 solution에만 있다.
// =====================================================================
#pragma once

#include <string>
#include <utility>
#include <vector>

#include "ch16_adv_observe_cpp/rules.hpp"

namespace ch16_adv_observe_cpp {

// TODO-A1: 증상 서술을 재현 명세(ReproSpec)로 완성하라
// (rules.hpp의 kReproRequired 항목을 모두 채울 것).
ReproSpec design_repro_spec(const std::string& symptom);

// TODO-A4: 정보 로그율 상한을 만족하는 throttle 값을 정하라.
double design_log_policy(double max_rate);

// TODO-A6: v!=1 경계·속성 케이스 목록을 반환하라.
// [문법] std::pair<double,double>는 Python 튜플 (v, decel) 대응.
std::vector<std::pair<double, double>> strengthen_stop_distance_tests();

}  // namespace ch16_adv_observe_cpp
