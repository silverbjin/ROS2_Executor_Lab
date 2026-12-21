// Python 원본 대응: ch13_adv_ws/src/ch13_adv_profile/ch13_adv_profile/stream_pub.py
// 의 make_qos()/add_qos_args()와 각 파일의 argparse/print 보조 부분을
// C++로 옮긴 공용 헤더. ch13_adv_network·ch13_adv_ops도 이 헤더를 쓴다
// (Python판에서 두 패키지가 ch13_adv_profile을 import한 것과 같은 구조).
#pragma once

#include <chrono>
#include <cstdio>
#include <map>
#include <string>

#include "rclcpp/rclcpp.hpp"

namespace ch13_adv_profile {

// [문법] using 별칭은 Python의 `from x import y as z`와 비슷하다.
// 긴 타입 이름을 짧게 줄여 쓴다.
using ArgMap = std::map<std::string, std::string>;

// Python argparse 대응: --key value 쌍을 map(딕셔너리)에 담는다.
// argparse의 choices 검사는 각 실행 파일이 값 범위를 확인하는 것으로
// 대신한다(잘못된 값이면 사용법을 출력하고 종료 코드 2).
inline ArgMap parse_args(int argc, char ** argv)
{
  ArgMap args;
  // [문법] for 반복문의 초기화;조건;증감 3부분은 Python의 range()와 같다.
  for (int i = 1; i < argc; ++i) {
    std::string key = argv[i];  // char* (C 문자열)를 std::string으로 변환
    if (key == "--ros-args") {break;}  // ROS 인자는 rclcpp::init이 처리한다
    if (key.rfind("--", 0) == 0 && i + 1 < argc) {
      args[key.substr(2)] = argv[++i];
    }
  }
  return args;
}

inline std::string get_string(
  const ArgMap & args, const std::string & key, const std::string & fallback)
{
  auto it = args.find(key);  // it는 반복자(iterator). Python 이터레이터와 유사
  return it == args.end() ? fallback : it->second;
}

inline double get_double(
  const ArgMap & args, const std::string & key, double fallback)
{
  auto it = args.find(key);
  return it == args.end() ? fallback : std::stod(it->second);
}

inline int get_int(const ArgMap & args, const std::string & key, int fallback)
{
  auto it = args.find(key);
  return it == args.end() ? fallback : std::stoi(it->second);
}

// Python str(float) 표기 흉내: 20.0 -> "20.0", 0.5 -> "0.5".
// 출력 계약(Ready 줄 등)을 Python판과 글자까지 맞추기 위한 보조 함수다.
inline std::string py_float(double value)
{
  char buf[64];  // [문법] 고정 크기 문자 배열. Python 문자열과 달리 크기를 정한다.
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

// Python f"{x:.6f}" 대응: 소수점 자릿수를 고정해 문자열로 만든다.
inline std::string fmt_fixed(double value, int precision)
{
  char buf[64];
  std::snprintf(buf, sizeof(buf), "%.*f", precision, value);
  return buf;
}

// Python time.time() 대응: epoch 기준 초 단위 실수.
// [문법] std::chrono는 시간 타입을 단위까지 타입으로 구분한다.
// duration<double>로 바꾸면 초 단위 실수가 된다.
inline double epoch_now()
{
  return std::chrono::duration<double>(
    std::chrono::system_clock::now().time_since_epoch()).count();
}

// QoS 관련 CLI 인자 묶음. Python add_qos_args()가 parser에 등록하던
// --reliability/--durability/--depth/--deadline-ms/--liveliness-lease-ms
// 다섯 인자와 기본값이 같다.
struct QosArgs {
  std::string reliability = "best_effort";
  std::string durability = "volatile";
  int depth = 10;
  int deadline_ms = 0;
  int liveliness_lease_ms = 0;
};

inline QosArgs parse_qos_args(const ArgMap & args)
{
  QosArgs qos;
  qos.reliability = get_string(args, "reliability", qos.reliability);
  qos.durability = get_string(args, "durability", qos.durability);
  qos.depth = get_int(args, "depth", qos.depth);
  qos.deadline_ms = get_int(args, "deadline-ms", qos.deadline_ms);
  qos.liveliness_lease_ms =
    get_int(args, "liveliness-lease-ms", qos.liveliness_lease_ms);
  return qos;
}

// argparse choices 검사 대응. 통과하면 true.
inline bool valid_qos_args(const QosArgs & qos)
{
  bool reliability_ok =
    qos.reliability == "best_effort" || qos.reliability == "reliable";
  bool durability_ok =
    qos.durability == "volatile" || qos.durability == "transient_local";
  return reliability_ok && durability_ok;
}

// 문자열 인자를 rclcpp QoS 프로파일로 바꾼다. Python make_qos() 대응.
// Python판 REL/DUR dict가 하던 이름->정책 변환을 여기서 한다.
inline rclcpp::QoS make_qos(const QosArgs & args)
{
  // [문법] rclcpp::QoS는 KeepLast(depth)로 만들고 정책 메서드를
  // 체이닝해 쌓는다. Python QoSProfile(reliability=..., depth=...)의
  // 키워드 인자 방식과 달리, 메서드 호출을 이어 붙이는 방식이다.
  rclcpp::QoS qos(rclcpp::KeepLast(args.depth));
  qos.reliability(
    args.reliability == "reliable" ? rclcpp::ReliabilityPolicy::Reliable :
    rclcpp::ReliabilityPolicy::BestEffort);
  qos.durability(
    args.durability == "transient_local" ?
    rclcpp::DurabilityPolicy::TransientLocal :
    rclcpp::DurabilityPolicy::Volatile);
  qos.history(rclcpp::HistoryPolicy::KeepLast);
  if (args.deadline_ms) {
    // Python Duration(nanoseconds=ms * 1_000_000) 대응.
    // std::chrono::milliseconds는 단위가 타입에 박혀 있어 환산 실수가 없다.
    qos.deadline(
      rclcpp::Duration(std::chrono::milliseconds(args.deadline_ms)));
  }
  if (args.liveliness_lease_ms) {
    qos.liveliness(rclcpp::LivelinessPolicy::Automatic);
    qos.liveliness_lease_duration(
      rclcpp::Duration(std::chrono::milliseconds(args.liveliness_lease_ms)));
  }
  return qos;
}

}  // namespace ch13_adv_profile
