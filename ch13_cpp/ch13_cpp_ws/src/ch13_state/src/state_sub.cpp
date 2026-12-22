// Python 원본 대응: ch13_ws/src/ch13_state/ch13_state/state_sub.py
// 인자로 고른 Durability로 지도 상태를 구독한다.
//
// 발행이 끝난 뒤에 띄우는 것이 핵심이다. transient_local이면 보관된
// 메시지를 받고, volatile이면 다음 발행이 있을 때까지 아무것도 받지 못한다.
#include <iostream>
#include <memory>
#include <string>

#include "ch13_state/common.hpp"
#include "ch13_state/rules.hpp"
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

namespace {

// [문법] class 상속: Python class StateSubscriber(Node): 에 해당한다.
class StateSubscriber : public rclcpp::Node
{
public:
  explicit StateSubscriber(const std::string & durability)
  : Node("state_sub", "/ch13"), received_(0)
  {
    // Reliability는 발행자와 같은 Reliable로 고정하고 Durability만
    // 인자로 바꾼다. volatile 구독자는 연결은 되지만 보관본을 받지
    // 못하고, transient_local 구독자만 늦게 접속해도 이전 상태를 받는다.
    rclcpp::QoS qos(rclcpp::KeepLast(ch13_state::kStateDepth));
    qos.reliable();
    qos.durability(ch13_state::durability_policy(durability));
    // Python SubscriptionEventCallbacks(incompatible_qos=...) 대응.
    // 발행자를 volatile로 바꾼 응용 A에서는 transient_local 요구가
    // 발행자보다 엄격해져 이 이벤트가 발생한다.
    rclcpp::SubscriptionOptions options;
    options.event_callbacks.incompatible_qos_callback =
      [this](rclcpp::QOSRequestedIncompatibleQoSInfo & info) {
        ch13_state::print_incompatible_qos(info);
      };
    // [문법] create_subscription<메시지타입>의 <...>는 템플릿 인자다.
    // 콜백 매개변수 String::SharedPtr는 Python on_state(self, msg)의
    // msg에 해당하며, 필드는 msg->data로 읽는다.
    subscription_ = create_subscription<std_msgs::msg::String>(
      "map_state", qos,
      [this](const std_msgs::msg::String::SharedPtr msg) { on_state(msg); },
      options);
  }

  int received() const { return received_; }

private:
  void on_state(const std_msgs::msg::String::SharedPtr msg)
  {
    ++received_;
    std::cout << "RX " << received_ << " " << msg->data << std::endl;
  }

  int received_;
  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr subscription_;
};

}  // namespace

int main(int argc, char ** argv)
{
  // Python argparse(choices=['volatile', 'transient_local']) 대응.
  auto args = ch13_state::positional_args(argc, argv);
  if (args.size() != 1 ||
    (args[0] != "volatile" && args[0] != "transient_local"))
  {
    std::cerr << "usage: state_sub {volatile,transient_local}" << std::endl;
    return 2;
  }
  rclcpp::init(argc, argv);
  auto node = std::make_shared<StateSubscriber>(args[0]);
  std::cout << "Ready /ch13/map_state durability=" << args[0] << std::endl;
  rclcpp::spin(node);
  std::cout << "DONE received=" << node->received() << std::endl;
  rclcpp::shutdown();
  return 0;
}
