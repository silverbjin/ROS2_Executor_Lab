# Day 1 독해 워크시트 — 파일 구조 나눠 읽기 (학생용)

- 시간: 실습 60분 중 배분(독해 20/빈칸 20/수정 20, Day3은 25/15/20)
- 원칙: 문법 → 실제 코드 위치 → 독해·수정. 치트시트 사용 허용.
- 기록: 막힌 문법과 위치를 워크북 Evidence에 남긴다.

## 과제
1. 헤더·네임스페이스·클래스·생성자·main 구간을 표시하라.
2. ::가 붙은 이름의 소속을 적어라.
3. 멤버 변수와 멤버 함수를 구분하라.

## 코드 발췌 (원본 위치 표기)
// 파일 하나는 어떻게 나뉘는가? — docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:3-14
```cpp
#include <chrono>
#include <iostream>
#include <memory>
#include <set>
#include <string>
#include <thread>
#include <vector>

#include "ch13_adv_profile/common.hpp"
#include "ch13_adv_profile/rules.hpp"
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"
```

// ::는 무엇을 뜻하는가? — docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:16-23
```cpp
namespace {

struct Args {
  std::string topic = "/ch13_adv/stream";
  double duration = 8.0;
  int process_ms = 0;
  ch13_adv_profile::QosArgs qos;
};
```

// 노드 클래스 골격은 어떻게 읽는가? — docs/ch13/CPP/R01/ch13_adv_cpp_ws/src/ch13_adv_profile/src/stream_sub.cpp:25-30
```cpp
class StreamSub : public rclcpp::Node
{
public:
  explicit StreamSub(const Args & args)
  : Node("stream_sub"), args_(args)
  {
```

## 기록란
- 막힌 문법/위치:
- 확인 방법(빌드·테스트·출력):
- 원복 여부(수정 과제):
