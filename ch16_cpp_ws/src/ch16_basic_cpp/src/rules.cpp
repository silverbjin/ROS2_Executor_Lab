// =====================================================================
// CH16 본편 C++판 — rules.cpp (구현부)
// Python 원본: docs/ch16/P04/R01/ch16_ws/src/ch16_basic/ch16_basic/rules.py
// ROS에 의존하지 않는 순수 로직이라 gtest로 단위 테스트할 수 있다
// (Python판이 pytest/unittest로 rules.py만 떼어 테스트한 것과 같다).
// =====================================================================
#include "ch16_basic_cpp/rules.hpp"  // 내 헤더는 " " 로 포함한다.

#include <cmath>      // std::isfinite — Python math.isfinite 대응.
#include <stdexcept>  // std::invalid_argument — Python ValueError 대응.

namespace ch16_basic_cpp {

// [문법] 정의는 선언과 시그니처가 정확히 같아야 한다. 중괄호 { }가
// Python의 들여쓰기 블록을 대신하고, 문장 끝에는 세미콜론 ; 을 붙인다.
double compute_stop_distance(double v, double decel) {
  // [문법] !는 not, ||는 or, &&는 and. Python과 기호가 다르다.
  if (!std::isfinite(v) || !std::isfinite(decel)) {
    // [문법] throw로 예외를 던진다. Python raise ValueError(...) 대응.
    // 받는 쪽은 try/catch로 잡는다(fault_node.cpp 참조).
    throw std::invalid_argument("v and decel must be finite");
  }
  if (v < 0.0) {
    throw std::invalid_argument("v is a speed magnitude and must be >= 0");
  }
  if (decel <= 0.0) {
    throw std::invalid_argument("decel is a deceleration magnitude and must be > 0");
  }
  return v * v / (2.0 * decel);  // 2.0처럼 소수점을 붙이면 double 연산.
}

std::vector<std::string> marker_display_reasons(
    double scale, double alpha, const std::string& frame_id,
    const std::string& expected_frame) {
  // [문법] 지역 변수 선언: 타입 이름; Python reasons = [] 대응.
  // vector는 비어 있는 상태로 시작한다.
  std::vector<std::string> reasons;
  if (scale <= 0.0) {
    reasons.push_back("scale_zero");  // Python reasons.append(...) 대응.
  }
  if (alpha <= 0.0) {
    reasons.push_back("alpha_zero");
  }
  // [문법] std::string의 != 는 내용 비교다. Python과 같은 감각으로
  // 쓰면 된다(포인터 비교가 아니다).
  if (frame_id != expected_frame) {
    reasons.push_back("frame_mismatch");
  }
  return reasons;  // vector를 값으로 반환 — 이동(move) 의미론으로
                   // 복사가 생략되므로 Python처럼 부담 없이 반환한다.
}

bool marker_display_ok(double scale, double alpha,
                       const std::string& frame_id,
                       const std::string& expected_frame) {
  // [문법] .empty()는 Python의 not reasons (빈 목록 검사) 대응.
  return marker_display_reasons(scale, alpha, frame_id, expected_frame).empty();
}

}  // namespace ch16_basic_cpp
