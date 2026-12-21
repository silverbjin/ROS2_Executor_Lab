// Python 원본: docs/ch15/P04/R01/ch15_ws/src/ch15_basic/ch15_basic/rules.py
#include "ch15_basic_cpp/rules.hpp"

// [문법] <algorithm>·<map>·<utility>: 표준 라이브러리 헤더.
//        Python 표준 모듈(import re 등)에 대응한다.
#include <map>
#include <utility>

namespace ch15_basic_cpp
{
namespace
{
// [문법] 이름 없는 네임스페이스: 이 파일 안에서만 보이는 헬퍼.
//        Python 모듈의 _접두사 관례(_strip)와 같은 의도다.
std::string strip_slashes(const std::string & text)
{
  // [문법] size_t: 부호 없는 크기 타입. Python int와 달리 음수가 없다.
  std::size_t begin = 0;
  std::size_t end = text.size();
  while (begin < end && text[begin] == '/') { ++begin; }
  while (end > begin && text[end - 1] == '/') { --end; }
  // substr(시작, 길이): Python 슬라이싱 text[begin:end]에 대응.
  return text.substr(begin, end - begin);
}
}  // namespace

std::string absolute_topic(const std::string & namespace_name,
  const std::string & topic)
{
  // [문법] auto: 컴파일러가 타입을 추론한다. Python 동적 타입과 달리
  //        컴파일 시점에 타입이 하나로 확정된다(여기서는 std::string).
  const auto clean_topic = strip_slashes(topic);
  const auto ns = strip_slashes(namespace_name);
  // [문법] 삼항 연산자 조건 ? 값1 : 값2. Python의 값1 if 조건 else 값2.
  //        문자열 + 연산은 Python과 같은 연결이지만 양쪽이 std::string이어야 한다.
  return ns.empty() ? "/" + clean_topic : "/" + ns + "/" + clean_topic;
}

bool publish_allowed(const std::string & state)
{
  // [문법] == 비교: std::string은 내용 비교가 된다(Python str ==와 동일).
  return state == "active";
}

std::optional<std::string> valid_transition(const std::string & state,
  const std::string & transition)
{
  // [문법] std::map: Python dict에 대응하는 순서 있는 연관 컨테이너.
  //        키는 std::pair(두 값 묶음, Python 튜플 키에 대응)다.
  // [문법] static const: 최초 호출 때 한 번만 만들어지는 상수 표.
  //        Python 모듈 전역 dict를 함수 안에 숨긴 형태다.
  static const std::map<std::pair<std::string, std::string>, std::string>
  table = {
    {{"unconfigured", "configure"}, "inactive"},
    {{"inactive", "activate"}, "active"},
    {{"active", "deactivate"}, "inactive"},
    {{"inactive", "cleanup"}, "unconfigured"},
    {{"unconfigured", "shutdown"}, "finalized"},
    {{"inactive", "shutdown"}, "finalized"},
    {{"active", "shutdown"}, "finalized"},
  };
  // find: Python dict.get에 대응. 없으면 end() 반복자를 돌려준다.
  const auto it = table.find({state, transition});
  if (it == table.end()) {
    // [문법] std::nullopt: "값 없음". Python None 반환에 대응한다.
    return std::nullopt;
  }
  return it->second;  // ->second: pair의 두 번째 값(Python 튜플 [1])
}

}  // namespace ch15_basic_cpp
