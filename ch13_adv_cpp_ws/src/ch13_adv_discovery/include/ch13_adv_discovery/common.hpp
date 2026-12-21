// Python 원본 대응: ch13_adv_ws/src/ch13_adv_discovery/ch13_adv_discovery/*.py
// 의 argparse/print 보조 부분을 C++로 옮긴 공용 헤더.
// Python판 이 패키지는 ch13_adv_profile을 import하지 않으므로,
// 인자 파싱 보조를 패키지 안에 따로 둔다.
#pragma once

#include <chrono>
#include <cstdio>
#include <map>
#include <string>

namespace ch13_adv_discovery {

// [문법] using 별칭은 Python의 `from x import y as z`와 비슷하다.
using ArgMap = std::map<std::string, std::string>;

// Python argparse 대응: --key value 쌍을 map(딕셔너리)에 담는다.
inline ArgMap parse_args(int argc, char ** argv)
{
  ArgMap args;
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

// Python f"{x:.6f}" 대응: 소수점 자릿수를 고정해 문자열로 만든다.
inline std::string fmt_fixed(double value, int precision)
{
  char buf[64];  // [문법] 고정 크기 문자 배열. Python 문자열과 달리 크기를 정한다.
  std::snprintf(buf, sizeof(buf), "%.*f", precision, value);
  return buf;
}

// Python time.time() 대응: epoch 기준 초 단위 실수.
inline double epoch_now()
{
  return std::chrono::duration<double>(
    std::chrono::system_clock::now().time_since_epoch()).count();
}

}  // namespace ch13_adv_discovery
