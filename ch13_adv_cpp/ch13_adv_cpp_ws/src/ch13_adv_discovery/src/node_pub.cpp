// Python 원본 대응: ch13_adv_ws/src/ch13_adv_discovery/ch13_adv_discovery/node_pub.py
// 네임스페이스 지정 가능 단순 발행자 (LAB-A4/A5).
#include <chrono>
#include <iostream>
#include <memory>
#include <string>

#include "ch13_adv_discovery/common.hpp"
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

int main(int argc, char ** argv)
{
  auto arg_map = ch13_adv_discovery::parse_args(argc, argv);
  std::string ns = ch13_adv_discovery::get_string(arg_map, "namespace", "");
  std::string topic =
    ch13_adv_discovery::get_string(arg_map, "topic", "status");
  int count = ch13_adv_discovery::get_int(arg_map, "count", 20);
  double rate = ch13_adv_discovery::get_double(arg_map, "rate", 10.0);
  double warmup_sec =
    ch13_adv_discovery::get_double(arg_map, "warmup-sec", 0.0);

  rclcpp::init(argc, argv);
  // Python Node("node_pub", namespace=args.namespace or None) 대응.
  // rclcpp Node 생성자는 (이름, 네임스페이스) 순서이며, 빈 값 대신
  // 루트 "/"를 넘긴다. launch가 --ros-args로 주는 네임스페이스
  // 리매핑(__ns)은 rclcpp::init이 처리해 이 값보다 우선한다.
  // [문법] std::make_shared<T>(...)는 객체를 힙에 만들고 SharedPtr로
  // 감싼다. Python Node(...) 생성에 대응한다.
  auto node = std::make_shared<rclcpp::Node>(
    "node_pub", ns.empty() ? std::string("/") : ns);
  rclcpp::QoS qos(rclcpp::KeepLast(50));
  qos.reliability(rclcpp::ReliabilityPolicy::Reliable);
  auto pub = node->create_publisher<std_msgs::msg::String>(topic, qos);

  rclcpp::executors::SingleThreadedExecutor executor;
  executor.add_node(node);
  double warm_end = ch13_adv_discovery::epoch_now() + warmup_sec;
  while (rclcpp::ok() && ch13_adv_discovery::epoch_now() < warm_end) {
    executor.spin_once(std::chrono::milliseconds(50));
  }
  int seq = 0;
  while (rclcpp::ok() && seq < count) {
    ++seq;
    std_msgs::msg::String msg;
    msg.data = "seq=" + std::to_string(seq) +
      " t=" + ch13_adv_discovery::fmt_fixed(
      ch13_adv_discovery::epoch_now(), 6);
    pub->publish(msg);
    // Python spin_once(node, timeout_sec=1.0 / rate) 대응.
    executor.spin_once(
      // [문법] duration_cast는 시간 단위를 명시적으로 바꾼다.
      std::chrono::duration_cast<std::chrono::nanoseconds>(
        std::chrono::duration<double>(1.0 / rate)));
  }
  executor.remove_node(node);
  std::cout << "DONE sent=" << seq
            << " namespace=" << (ns.empty() ? "/" : ns)
            << " topic=" << topic << std::endl;
  rclcpp::shutdown();
  return 0;
}
