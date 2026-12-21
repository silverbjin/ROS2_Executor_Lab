// =====================================================================
// CH16 본편 C++판 — rules.hpp (선언부)
// Python 원본: docs/ch16/P04/R01/ch16_ws/src/ch16_basic/ch16_basic/rules.py
//
// [Python과 비교] Python은 .py 파일 하나에 함수 정의가 곧 선언이자
// 구현이다. C++은 보통 헤더(.hpp)에 "선언"(이름·인자·반환 타입 약속)을,
// 소스(.cpp)에 "구현"(실제 코드)을 나눈다. 다른 파일은 이 헤더만
// #include 하면 함수를 쓸 수 있고, 구현은 링크 단계에서 연결된다.
// =====================================================================
#pragma once  // [문법] 인클루드 가드: 이 헤더가 한 번역 단위에 두 번
              // 포함돼도 한 번만 읽히게 한다. Python의 import 캐시와
              // 비슷한 중복 방지 장치다.

#include <string>  // [문법] std::string — Python str에 대응. 표준
                   // 라이브러리 헤더는 < > 로, 내 헤더는 " " 로 감싼다.
#include <vector>  // [문법] std::vector<T> — Python list에 대응하는
                   // 동적 배열. <T>는 템플릿 인자(원소 타입)다.

// [문법] namespace: 이름 충돌을 막는 이름 공간. Python 모듈이 만드는
// 이름 공간(ch16_basic.rules.compute_stop_distance)과 같은 역할이다.
// 쓸 때는 ch16_basic_cpp::compute_stop_distance 처럼 :: 로 접근한다.
namespace ch16_basic_cpp {

// [문법] 함수 선언: 반환타입 이름(인자타입 인자이름, ...);
// Python의 def compute_stop_distance(v, decel): 와 달리 인자와 반환값의
// 타입을 컴파일 시점에 명시한다. double은 Python float에 대응한다.
// 경계 계약(P03 §4): 음수 속도, decel<=0, NaN·무한대는
// std::invalid_argument 예외를 던진다(Python ValueError 대응).
double compute_stop_distance(double v, double decel);

// [문법] const std::string& — 참조(&)는 복사 없이 원본을 가리키고,
// const는 "읽기만 하겠다"는 약속이다. Python은 객체 참조를 넘기므로
// 기본이 참조 전달이지만, C++은 값 전달(복사)이 기본이라 큰 객체는
// const 참조로 넘기는 것이 관례다.
// 기본 인자 = "map" 은 Python의 expected_frame="map" 과 같다.
std::vector<std::string> marker_display_reasons(
    double scale, double alpha, const std::string& frame_id,
    const std::string& expected_frame = "map");

bool marker_display_ok(double scale, double alpha,
                       const std::string& frame_id,
                       const std::string& expected_frame = "map");

}  // namespace ch16_basic_cpp
