// Python 원본 대응: ch13_ws/src/ch13_basic/ch13_basic/sensor_pub.py,
// sensor_sub.py 의 인자 파싱(argparse/remove_ros_args)과 정책 이름 ->
// QoS enum 변환 딕셔너리(RELIABILITY/DURABILITY)를 C++로 옮긴 공용 헤더.
#pragma once

#include <iostream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

#include "rclcpp/rclcpp.hpp"
#include "rmw/types.h"

namespace ch13_basic {

// Python argparse + remove_ros_args() 대응: 위치 인자만 모아 돌려준다.
// --ros-args 뒤는 ROS 런타임 인자라서 여기서 끊는다. rclcpp::init에는
// 원래 argv를 그대로 넘겨야 그 인자들이 실제로 적용된다.
// [문법] std::vector<std::string>은 Python list[str]에 해당하는
// 가변 길이 배열이다. push_back이 list.append에 해당한다.
inline std::vector<std::string> positional_args(int argc, char ** argv)
{
  std::vector<std::string> args;
  // [문법] for 반복문의 초기화;조건;증감 3부분은 Python의 range()와 같다.
  // argv[0]은 프로그램 이름이라 1부터 읽는다.
  for (int i = 1; i < argc; ++i) {
    std::string key = argv[i];  // char* (C 문자열)를 std::string으로 변환
    if (key == "--ros-args") {break;}  // [문법] break는 Python과 같다
    if (key == "--") {continue;}       // argparse의 구분자 -- 대응
    args.push_back(key);
  }
  return args;
}

// Python 딕셔너리 RELIABILITY = {'best_effort': ReliabilityPolicy.BEST_EFFORT,
// ...} 대응. rules.hpp의 문자열 설정을 rclcpp enum으로 바꾼다.
// [문법] rclcpp::ReliabilityPolicy는 enum class(열거형 클래스)다.
// Python enum과 달리 Reliable처럼 스코프를 붙여 써야 하고, 정수와
// 암묵적으로 섞이지 않는다.
inline rclcpp::ReliabilityPolicy reliability_policy(std::string_view name)
{
  if (name == "best_effort") {return rclcpp::ReliabilityPolicy::BestEffort;}
  if (name == "reliable") {return rclcpp::ReliabilityPolicy::Reliable;}
  throw std::invalid_argument("unknown reliability: " + std::string(name));
}

inline rclcpp::DurabilityPolicy durability_policy(std::string_view name)
{
  if (name == "volatile") {return rclcpp::DurabilityPolicy::Volatile;}
  if (name == "transient_local") {
    return rclcpp::DurabilityPolicy::TransientLocal;
  }
  throw std::invalid_argument("unknown durability: " + std::string(name));
}

// INCOMPATIBLE_QOS 이벤트의 last_policy_kind를 사람이 읽는 이름으로 바꾼다.
// Python판은 rclpy enum 표기(QoSPolicyKind.RELIABILITY 등)를 그대로 찍고,
// C++판은 rmw C enum이라 이름 문자열로 바꿔 찍는다. 줄 형식은 같다.
// [문법] switch/case는 값 하나를 여러 경우와 비교하는 분기다.
// Python 3.10+의 match와 비슷하지만, 각 case 끝의 return/break를
// 빠뜨리면 다음 case로 흘러내리므로 주의한다.
inline std::string policy_kind_name(rmw_qos_policy_kind_t kind)
{
  switch (kind) {
    case RMW_QOS_POLICY_DURABILITY: return "DURABILITY";
    case RMW_QOS_POLICY_DEADLINE: return "DEADLINE";
    case RMW_QOS_POLICY_LIVELINESS: return "LIVELINESS";
    case RMW_QOS_POLICY_RELIABILITY: return "RELIABILITY";
    case RMW_QOS_POLICY_HISTORY: return "HISTORY";
    case RMW_QOS_POLICY_LIFESPAN: return "LIFESPAN";
    case RMW_QOS_POLICY_DEPTH: return "DEPTH";
    case RMW_QOS_POLICY_LIVELINESS_LEASE_DURATION:
      return "LIVELINESS_LEASE_DURATION";
    case RMW_QOS_POLICY_AVOID_ROS_NAMESPACE_CONVENTIONS:
      return "AVOID_ROS_NAMESPACE_CONVENTIONS";
    case RMW_QOS_POLICY_INVALID: return "INVALID";
  }
  return "UNKNOWN(" + std::to_string(static_cast<int>(kind)) + ")";
}

// Python on_incompatible_qos()와 같은 한 줄을 찍는다.
// 연결이 막히면 메시지 콜백이 아예 오지 않으므로, 막혔다는 사건 자체를
// 찍어야 "발행은 되는데 수신 0건"의 원인을 증거로 남길 수 있다.
inline void print_incompatible_qos(
  const rclcpp::QOSRequestedIncompatibleQoSInfo & info)
{
  // [문법] std::cout << ... << std::endl 이 Python print()에 해당한다.
  // std::endl은 줄바꿈 + flush라서 print(..., flush=True)와 같은 효과다.
  std::cout << "INCOMPATIBLE_QOS total_count=" << info.total_count
            << " last_policy_kind=" << policy_kind_name(info.last_policy_kind)
            << std::endl;
}

}  // namespace ch13_basic
