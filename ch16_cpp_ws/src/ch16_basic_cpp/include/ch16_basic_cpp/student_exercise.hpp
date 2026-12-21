// =====================================================================
// CH16 본편 C++판 — student_exercise.hpp (학생 TODO 스텁 선언)
// Python 원본: docs/ch16/P04/R01/ch16_ws/src/ch16_basic/ch16_basic/student_exercise.py
// TODO-2/TODO-3 스텁을 유지한다. 완성본은 강사용 solution에만 있다.
// =====================================================================
#pragma once

#include <functional>  // std::function — 콜백을 담는 타입.
#include <stdexcept>
#include <string>

namespace ch16_basic_cpp {

// TODO-3: P03 §4 경계 계약을 구현하라.
// v는 속도 크기, decel은 감속도 크기다.
// 음수 속도, decel<=0, NaN·무한대는 std::invalid_argument를 던진다.
double compute_stop_distance_exercise(double v, double decel);

// TODO-2: 정지 명령을 먼저 발행하고, 그다음 오류를 기록하라.
// [문법] std::function<void(double)>는 "double을 받아 아무것도
// 반환하지 않는 호출 가능 객체" 타입이다. Python에서는 함수 객체를
// 그냥 인자로 넘기지만, C++은 콜백의 시그니처를 타입으로 적어야 한다.
// fault는 잡은 예외 객체 — const 참조로 받아 복사 없이 읽는다.
// 정지 명령을 발행했으면 true를 반환한다.
bool safe_stop_on_fault(const std::function<void(double)>& publish_cmd,
                        const std::function<void(const std::string&)>& log_error,
                        const std::exception& fault);

}  // namespace ch16_basic_cpp
