// Python 원본 대응: ch13_ws/src/ch13_watchdog/ch13_watchdog/qos_design.py
// 토픽 5개 QoS 설계표를 출력하고 권장안과 대조한다. ROS 통신은 하지 않는다.
// Python판이 rclpy를 import하지 않듯, 이 파일도 rclcpp를 include하지 않는다.
#include <iomanip>
#include <iostream>
#include <map>
#include <string>
#include <utility>

#include "ch13_watchdog/rules.hpp"

int main()
{
  // Python f'{"topic":<16} {"reliability":<12} ...' 의 왼쪽 정렬
  // 너비 지정 대응. std::left와 std::setw(너비)를 조합한다.
  // [문법] std::setw는 바로 다음 출력 하나에만 적용되고, std::left는
  // 바꿀 때까지 유지된다.
  std::cout << std::left << std::setw(16) << "topic" << ' '
            << std::setw(12) << "reliability" << ' '
            << std::setw(16) << "durability" << ' '
            << "depth  근거" << '\n';
  std::map<std::string, std::pair<std::string, std::string>> design;
  for (const auto & row : ch13_watchdog::kRecommended) {
    design[row.topic] = {row.reliability, row.durability};
    std::cout << std::setw(16) << row.topic << ' '
              << std::setw(12) << row.reliability << ' '
              << std::setw(16) << row.durability << ' '
              << std::setw(6) << row.depth << ' ' << row.why << '\n';
  }
  const auto problems = ch13_watchdog::check_design(design);
  if (!problems.empty()) {
    for (const auto & problem : problems) {
      std::cout << "PROBLEM " << problem << '\n';
    }
    return 1;
  }
  std::cout << "DESIGN OK topics=" << design.size() << '\n';
  return 0;
}
