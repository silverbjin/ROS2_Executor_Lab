// Python 원본 대응: ch13_ws/src/ch13_watchdog/ch13_watchdog/
// heartbeat_pub.py 의 argparse(--stop-after)와 watchdog_sub.py 의
// INCOMPATIBLE_QOS 출력 보조를 C++로 옮긴 공용 헤더.
#pragma once

#include <cstdio>
#include <iostream>
#include <map>
#include <string>

#include "rclcpp/rclcpp.hpp"
#include "rmw/types.h"

namespace ch13_watchdog {

// [문법] using 별칭은 Python의 `from x import y as z`와 비슷하다.
// 긴 타입 이름을 짧게 줄여 쓴다.
using ArgMap = std::map<std::string, std::string>;

// Python argparse 대응: --key value 쌍을 map(딕셔너리)에 담는다.
// --ros-args 뒤는 ROS 런타임 인자라서 여기서 끊는다(remove_ros_args 대응).
inline ArgMap parse_args(int argc, char ** argv)
{
  ArgMap args;
  for (int i = 1; i < argc; ++i) {  // argv[0]은 프로그램 이름
    std::string key = argv[i];
    if (key == "--ros-args") {break;}
    // [문법] rfind("--", 0) == 0 은 Python key.startswith("--") 대응이다.
    if (key.rfind("--", 0) == 0 && i + 1 < argc) {
      args[key.substr(2)] = argv[++i];
    }
  }
  return args;
}

// map에서 double 값을 꺼낸다. 없으면 fallback을 돌려준다.
// std::stod는 Python float(문자열)에 해당하며, 숫자가 아니면
// std::invalid_argument 예외를 던진다(argparse 오류에 해당).
inline double get_double(
  const ArgMap & args, const std::string & key, double fallback)
{
  // [문법] auto는 컴파일러가 타입을 추론하게 한다. Python처럼 타입을
  // 안 쓰는 것이 아니라, 타입은 정해져 있되 표기를 생략하는 것이다.
  auto it = args.find(key);  // it는 반복자(iterator). Python 이터레이터와 유사
  // 삼항 연산자 A ? B : C 는 Python의 B if A else C 에 해당한다.
  return it == args.end() ? fallback : std::stod(it->second);
}

// Python str(float) 표기 흉내: 3.0 -> "3.0", 0.5 -> "0.5".
// Ready 줄의 period=0.2s 같은 출력 계약을 Python판과 글자까지
// 맞추기 위한 보조 함수다.
inline std::string py_float(double value)
{
  char buf[64];
  std::snprintf(buf, sizeof(buf), "%g", value);
  std::string text = buf;
  if (text.find('.') == std::string::npos &&
    text.find('e') == std::string::npos &&
    text.find("inf") == std::string::npos &&
    text.find("nan") == std::string::npos)
  {
    text += ".0";
  }
  return text;
}

// INCOMPATIBLE_QOS 이벤트의 last_policy_kind를 사람이 읽는 이름으로 바꾼다.
// Python판은 rclpy enum 표기를 그대로 찍고, C++판은 rmw C enum이라
// 이름 문자열로 바꿔 찍는다. 줄 형식은 같다.
// [문법] switch/case는 값 하나를 여러 경우와 비교하는 분기다.
// Python match와 비슷하지만 각 case 끝의 return/break를 빠뜨리면
// 다음 case로 흘러내리므로 주의한다.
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

// Python on_incompatible_qos()와 같은 한 줄을 찍는다. 이 패키지에서는
// 양쪽 deadline이 어긋날 때(발행자 약속이 구독자 요구보다 길 때)
// 이 이벤트로 원인을 확인할 수 있다.
inline void print_incompatible_qos(
  const rclcpp::QOSRequestedIncompatibleQoSInfo & info)
{
  std::cout << "INCOMPATIBLE_QOS total_count=" << info.total_count
            << " last_policy_kind=" << policy_kind_name(info.last_policy_kind)
            << std::endl;
}

}  // namespace ch13_watchdog
