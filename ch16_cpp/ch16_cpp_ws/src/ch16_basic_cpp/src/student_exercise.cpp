// =====================================================================
// CH16 본편 C++판 — student_exercise.cpp (학생 TODO 스텁)
// Python 원본: docs/ch16/P04/R01/ch16_ws/src/ch16_basic/ch16_basic/student_exercise.py
// 핵심 노드는 완성본이라 실습 전에도 기준 데모가 동작한다.
// =====================================================================
#include "ch16_basic_cpp/student_exercise.hpp"
// 힌트(TODO-2): 예외가 났을 때 안전 동작과 기록 중 무엇이 먼저여야 하는지, 그리고 예외를 어디까지 좁게 잡아야 콜백 밖으로 번지지 않는지 순서로 생각하라.
// 관련 슬라이드: 본편 S-17 「콜백 예외는 어디까지 번질까요?」, S-32 「재생 무수신과 노드 사망 — 조건을 나눠 봅니다」
// 힌트(TODO-3): 구현 전에 입력 분류 표부터 만들라. 허용되는 입력과 오류로 처리할 경계 입력을 나누고, ROS 통신과 분리된 순수 함수로 두면 단위 테스트로 계약을 확인할 수 있다.
// 관련 슬라이드: 본편 S-19 「테스트하기 쉬운 구조 — 판정 로직을 분리합니다」, S-24 「예측: 잘못된 공식이 테스트를 통과할까요?」

namespace ch16_basic_cpp {

// [문법] 사용하지 않는 인자는 이름만 적고 쓰지 않으면 컴파일러 경고가
// 날 수 있다. (void)v; 처럼 명시하거나, 아래처럼 인자 이름을 생략한다.
double compute_stop_distance_exercise(double /*v*/, double /*decel*/) {
  // Python raise NotImplementedError 대응. std::logic_error는
  // "아직 구현 안 됨" 같은 프로그램 논리 오류를 나타낸다.
  throw std::logic_error("TODO-3: implement compute_stop_distance");
}

bool safe_stop_on_fault(
    const std::function<void(double)>& /*publish_cmd*/,
    const std::function<void(const std::string&)>& /*log_error*/,
    const std::exception& /*fault*/) {
  throw std::logic_error("TODO-2: implement the safety stop path");
}

}  // namespace ch16_basic_cpp
