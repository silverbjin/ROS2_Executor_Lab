// =====================================================================
// CH16 본편 C++판 — student_exercise.cpp (학생 TODO 스텁)
// Python 원본: docs/ch16/P04/R01/ch16_ws/src/ch16_basic/ch16_basic/student_exercise.py
// 핵심 노드는 완성본이라 실습 전에도 기준 데모가 동작한다.
// =====================================================================
#include "ch16_basic_cpp/student_exercise.hpp"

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
