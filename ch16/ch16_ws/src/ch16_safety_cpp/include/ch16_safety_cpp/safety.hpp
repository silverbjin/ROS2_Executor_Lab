#pragma once
namespace ch16_safety_cpp {
// P03 section 4 boundary contract, shared with the Python rules.
// Throws std::invalid_argument on negative speed, decel <= 0,
// NaN or infinity. TODO-3 (student): reimplement in the exercise copy.
// 힌트(TODO-3): 구현 전에 입력 분류 표부터 만들라. 허용되는 입력과 오류로 처리할 경계 입력을 나누고, ROS 통신과 분리된 순수 함수로 두면 단위 테스트로 계약을 확인할 수 있다.
// 관련 슬라이드: 본편 S-19 「테스트하기 쉬운 구조 — 판정 로직을 분리합니다」, S-24 「예측: 잘못된 공식이 테스트를 통과할까요?」
double compute_stop_distance(double v, double decel);
}  // namespace ch16_safety_cpp
