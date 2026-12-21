// =====================================================================
// CH16 본편 C++판 — safety.hpp (기존 C++ 패키지 재사용 + 주석 보강)
// 원본: docs/ch16/P04/R01/ch16_ws/src/ch16_safety_cpp/include/ch16_safety_cpp/safety.hpp
// Python 대응: ch16_basic/rules.py의 compute_stop_distance와 같은
// P03 §4 경계 계약을 공유한다. 헤더에는 선언만 둔다(rules.hpp 참조).
// =====================================================================
#pragma once

namespace ch16_safety_cpp {

// 음수 속도, decel<=0, NaN·무한대이면 std::invalid_argument를 던진다
// (Python ValueError 대응). TODO-3(학생): exercise 사본에 다시 구현하라.
double compute_stop_distance(double v, double decel);

}  // namespace ch16_safety_cpp
