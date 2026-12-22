// Python 원본 대응: ch13_adv_ws/src/ch13_adv_network/ch13_adv_network/rmw_probe.py
// 현재 RMW 식별자와 자기 송수신 확인 (LAB-A3).
#include <chrono>
#include <iostream>
#include <memory>
#include <string>
#include <vector>

#include "ch13_adv_profile/common.hpp"
#include "rclcpp/rclcpp.hpp"
#include "rmw/rmw.h"  // RMW 식별자는 rclcpp가 아니라 rmw C API가 제공한다
#include "std_msgs/msg/string.hpp"

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  // Python get_rmw_implementation_identifier() 대응.
  // 반환값은 const char*(C 문자열)라 std::string으로 받아 둔다.
  std::string rmw = rmw_get_implementation_identifier();
  auto node = std::make_shared<rclcpp::Node>("rmw_probe");
  rclcpp::QoS qos(rclcpp::KeepLast(50));
  qos.reliability(rclcpp::ReliabilityPolicy::Reliable);
  std::vector<std::string> received;
  // Python lambda m: received.append(m.data) 대응.
  // [문법] [&received] 캡처는 지역 변수를 참조로 빌려 온다.
  // 콜백이 main보다 오래 살지 않으므로 안전하다.
  auto sub = node->create_subscription<std_msgs::msg::String>(
    "/ch13_adv/rmw_probe", qos,
    [&received](const std_msgs::msg::String & msg) {
      received.push_back(msg.data);
    });
  auto pub = node->create_publisher<std_msgs::msg::String>(
    "/ch13_adv/rmw_probe", qos);

  rclcpp::executors::SingleThreadedExecutor executor;
  executor.add_node(node);
  int sent = 0;
  double end = ch13_adv_profile::epoch_now() + 4.0;
  while (rclcpp::ok() && ch13_adv_profile::epoch_now() < end) {
    if (sent < 20) {
      ++sent;
      std_msgs::msg::String msg;
      msg.data = "seq=" + std::to_string(sent) +
        " t=" + ch13_adv_profile::fmt_fixed(
        ch13_adv_profile::epoch_now(), 6);
      pub->publish(msg);
    }
    executor.spin_once(std::chrono::milliseconds(50));
    if (received.size() >= 20) {
      break;
    }
  }
  executor.remove_node(node);
  std::cout << "RESULT rmw=" << rmw << " sent=" << sent
            << " received=" << received.size() << std::endl;
  rclcpp::shutdown();
  return 0;
}
