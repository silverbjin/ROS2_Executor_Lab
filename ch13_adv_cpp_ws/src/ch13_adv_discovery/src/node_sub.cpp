// Python 원본 대응: ch13_adv_ws/src/ch13_adv_discovery/ch13_adv_discovery/node_sub.py
// 네임스페이스 지정 가능 단순 구독자 (LAB-A4/A5).
#include <chrono>
#include <iostream>
#include <memory>
#include <string>
#include <vector>

#include "ch13_adv_discovery/common.hpp"
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

int main(int argc, char ** argv)
{
  auto arg_map = ch13_adv_discovery::parse_args(argc, argv);
  std::string ns = ch13_adv_discovery::get_string(arg_map, "namespace", "");
  std::string topic =
    ch13_adv_discovery::get_string(arg_map, "topic", "status");
  double duration =
    ch13_adv_discovery::get_double(arg_map, "duration", 6.0);

  rclcpp::init(argc, argv);
  // Python Node("node_sub", namespace=args.namespace or None) 대응.
  auto node = std::make_shared<rclcpp::Node>(
    "node_sub", ns.empty() ? std::string("/") : ns);
  rclcpp::QoS qos(rclcpp::KeepLast(50));
  qos.reliability(rclcpp::ReliabilityPolicy::Reliable);
  std::vector<std::string> received;
  // Python lambda m: received.append(m.data) 대응.
  // [문법] [&received] 캡처는 지역 변수를 참조로 빌려 온다.
  auto sub = node->create_subscription<std_msgs::msg::String>(
    topic, qos,
    [&received](const std_msgs::msg::String & msg) {
      received.push_back(msg.data);
    });

  rclcpp::executors::SingleThreadedExecutor executor;
  executor.add_node(node);
  double end = ch13_adv_discovery::epoch_now() + duration;
  while (rclcpp::ok() && ch13_adv_discovery::epoch_now() < end) {
    executor.spin_once(std::chrono::milliseconds(50));
  }
  executor.remove_node(node);
  std::cout << "RESULT namespace=" << (ns.empty() ? "/" : ns)
            << " topic=" << topic
            << " received=" << received.size() << std::endl;
  rclcpp::shutdown();
  return 0;
}
