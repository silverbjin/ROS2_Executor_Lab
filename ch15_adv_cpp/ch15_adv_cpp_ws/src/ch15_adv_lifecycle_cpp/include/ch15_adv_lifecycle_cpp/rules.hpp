// Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_lifecycle/
//             ch15_adv_lifecycle/rules.py
// 대응 관계: STACK/DEPENDS 상수, check_order/rollback_plan/shutdown_plan/
//            classify_states 함수 -> 같은 이름의 C++ 함수.
#pragma once

#include <map>     // std::map: Python dict
#include <string>
#include <utility> // std::pair: Python 튜플
#include <vector>  // std::vector: Python list

namespace ch15_adv_lifecycle_cpp
{

// [문법] inline 변수(C++17): 헤더에 정의해도 중복 정의 오류가 나지 않는다.
//        Python 모듈 전역 상수 STACK에 대응한다.
inline const std::vector<std::string> STACK = {
  "sensor", "perception", "planner", "controller"};

// [문법] std::map<std::string, std::vector<std::string>>:
//        Python dict[str, list[str]] 타입 표기에 대응한다.
inline const std::map<std::string, std::vector<std::string>> DEPENDS = {
  {"sensor", {}},
  {"perception", {"sensor"}},
  {"planner", {"perception"}},
  {"controller", {"planner"}},
};

// 순서표가 의존을 지키는지 위반 코드로 돌려준다.
std::vector<std::string> check_order(
  const std::vector<std::string> & order);

// [문법] 반환형 vector<pair<string,string>>: Python list[tuple[str,str]].
std::vector<std::pair<std::string, std::string>> rollback_plan(
  const std::vector<std::string> & configured,
  const std::vector<std::string> & activated);

std::vector<std::pair<std::string, std::string>> shutdown_plan(
  const std::vector<std::string> & order);

// 상태 map -> 전체 판정(Python dict 인자에 대응).
std::string classify_states(
  const std::map<std::string, std::string> & states);

}  // namespace ch15_adv_lifecycle_cpp
