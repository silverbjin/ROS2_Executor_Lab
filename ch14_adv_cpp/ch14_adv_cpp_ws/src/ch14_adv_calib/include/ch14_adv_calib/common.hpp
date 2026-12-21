// Python 원본 대응: ch14_adv_ws/src/ch14_adv_calib/ch14_adv_calib/extrinsic_broadcaster.py 의 argparse/print 보조 부분을 C++로 옮긴 공용 헤더.
// [문법] #pragma once는 Python에 없는 개념이다. 헤더가 여러 번 include돼도
// 한 번만 읽히게 막는다. Python의 import는 모듈을 한 번만 로딩하므로
// 이런 장치가 필요 없었다.
#pragma once

// [문법] #include는 Python의 import에 해당하지만, 텍스트를 그대로
// 붙여 넣는 전처리 지시자다. <...>는 시스템/라이브러리 헤더, "..."는
// 내 프로젝트 헤더를 뜻한다.
#include <cmath>
#include <cstdio>
#include <map>
#include <string>
#include <vector>

#include "geometry_msgs/msg/transform_stamped.hpp"
#include "rclcpp/rclcpp.hpp"

// [문법] namespace는 Python의 모듈 이름공간과 비슷하다. 이름 충돌을 막기
// 위해 패키지 이름으로 감싼다. 사용할 때는 ch14_adv_calib::함수 처럼 ::로 접근한다
// (Python의 모듈.함수에서 점(.)이 ::로 바뀐 셈이다).
namespace ch14_adv_calib {

// [문법] using 별칭은 Python의 `from x import y as z`와 비슷하다.
// 긴 타입 이름을 짧게 줄여 쓴다.
using ArgMap = std::map<std::string, std::string>;

// Python argparse 대응: --key value 쌍을 map(딕셔너리)에 담는다.
// [문법] const 참조(const ArgMap&)는 "복사하지 않고 읽기만 하겠다"는 뜻이다.
// Python은 객체 참조를 넘기므로 복사가 일어나지 않지만, C++에서 값으로
// 넘기면 복사가 일어난다. 그래서 큰 객체는 const&로 받는 것이 관례다.
inline ArgMap parse_args(int argc, char ** argv)
{
  ArgMap args;
  // [문법] for 반복문의 초기화;조건;증감 3부분은 Python의 range()와 같다.
  for (int i = 1; i < argc; ++i) {
    std::string key = argv[i];  // char* (C 문자열)를 std::string으로 변환
    if (key == "--ros-args") {break;}  // Python remove_ros_args() 대응
    if (key.rfind("--", 0) == 0 && i + 1 < argc) {
      args[key.substr(2)] = argv[++i];
    }
  }
  return args;
}

inline std::string get_string(
  const ArgMap & args, const std::string & key, const std::string & fallback)
{
  // [문법] auto는 컴파일러가 타입을 추론하게 한다. Python처럼 타입을
  // 안 쓰는 것이 아니라, 타입은 정해져 있되 표기를 생략하는 것이다.
  auto it = args.find(key);  // it는 반복자(iterator). Python 이터레이터와 유사
  return it == args.end() ? fallback : it->second;  // 삼항 연산자 = Python의 A if 조건 else B
}

inline double get_double(const ArgMap & args, const std::string & key, double fallback)
{
  auto it = args.find(key);
  // std::stod는 Python float(문자열)에 해당한다.
  return it == args.end() ? fallback : std::stod(it->second);
}

inline int get_int(const ArgMap & args, const std::string & key, int fallback)
{
  auto it = args.find(key);
  return it == args.end() ? fallback : std::stoi(it->second);
}

// Python str(float) 표기 흉내: 1.0 -> "1.0", 0.5 -> "0.5".
// 출력 계약(READY 줄 등)을 Python판과 글자까지 맞추기 위한 보조 함수다.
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

// Python f"{x:.2f}" 대응: 소수점 자릿수를 고정해 문자열로 만든다.
inline std::string fmt_fixed(double value, int precision)
{
  char buf[64];
  std::snprintf(buf, sizeof(buf), "%.*f", precision, value);
  return buf;
}

// TransformStamped 하나를 채운다. Python make_transform()과 같은 역할.
// [문법] 반환 타입을 앞에 쓰고, 매개변수마다 타입을 선언한다.
// Python def make_transform(node, parent, ...)와 비교해 보라.
inline geometry_msgs::msg::TransformStamped make_transform(
  const rclcpp::Time & stamp, const std::string & parent,
  const std::string & child, double x, double y, double z, double yaw_rad)
{
  geometry_msgs::msg::TransformStamped t;
  t.header.stamp = stamp;
  t.header.frame_id = parent;
  t.child_frame_id = child;
  t.transform.translation.x = x;
  t.transform.translation.y = y;
  t.transform.translation.z = z;
  // 회전은 쿼터니언으로 넣는다. 2D 회전(yaw)이면 z, w 두 성분으로 끝난다.
  t.transform.rotation.z = std::sin(yaw_rad / 2.0);
  t.transform.rotation.w = std::cos(yaw_rad / 2.0);
  return t;
}

}  // namespace ch14_adv_calib
