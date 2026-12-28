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
// 힌트(TODO-3): 구현 전에 입력 분류 표부터 만들라. 허용되는 입력과 오류로 처리할 경계 입력을 나누고, ROS 통신과 분리된 순수 함수로 두면 단위 테스트로 계약을 확인할 수 있다.
// 관련 슬라이드: 본편 S-19 「테스트하기 쉬운 구조 — 판정 로직을 분리합니다」, S-24 「예측: 잘못된 공식이 테스트를 통과할까요?」
double compute_stop_distance(double v, double decel);

}  // namespace ch16_safety_cpp
