// Python 원본: docs/ch15/P04/R01/ch15_ws/src/ch15_basic/ch15_basic/rules.py
// 대응 관계: rules.py의 함수 3개 -> 이 헤더의 선언 + rules.cpp의 정의.
//
// [문법] #pragma once: 헤더 중복 포함 방지. Python import가 모듈을 한 번만
//        읽는 것과 같은 효과를 전처리기가 보장한다.
#pragma once

// [문법] #include: Python import에 대응하지만, 컴파일 전에 파일 내용을
//        그대로 붙여 넣는 전처리 지시자다. <...>는 시스템/설치 경로에서 찾는다.
#include <optional>  // std::optional: Python의 "값 또는 None"에 대응
#include <string>    // std::string: Python str에 대응

// [문법] namespace: Python 모듈(ch15_basic.rules)이 만드는 이름 공간에 대응.
//        C++은 :: 연산자로 접근한다(ch15_basic_cpp::absolute_topic).
namespace ch15_basic_cpp
{

// [문법] 함수 선언(declaration): 이름·인자 타입·반환 타입만 적는다.
//        Python def와 달리 타입을 모두 명시해야 하며, 본문은 .cpp에 둔다.
// [문법] const std::string & : 참조(&)는 복사가 아닌 별칭 전달이다.
//        Python 객체 참조 전달과 비슷하지만, const가 붙으면 수정이 금지된다.
std::string absolute_topic(const std::string & namespace_name,
  const std::string & topic);

// Lifecycle publisher는 active 상태에서만 발행할 수 있다.
bool publish_allowed(const std::string & state);

// [문법] std::optional<std::string>: 값이 있거나 없을 수 있는 반환형.
//        Python판이 유효하지 않은 전이에 None을 돌려주는 것과 대응한다.
std::optional<std::string> valid_transition(const std::string & state,
  const std::string & transition);

}  // namespace ch15_basic_cpp
