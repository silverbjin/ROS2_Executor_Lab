// Python 원본 대응: ch13_ws/src/ch13_state/ch13_state/state_pub.py
// 지도 상태를 Transient Local로 한 건 발행한 뒤 노드를 유지한다.
//
// 발행자가 살아 있어야 보관 중인 메시지를 늦게 온 구독자에게 건넬 수 있다.
// 그래서 발행 후 종료하지 않고 계속 실행 상태를 유지한다.
#include <chrono>
#include <iostream>
#include <memory>
#include <string>

#include "ch13_state/common.hpp"
#include "ch13_state/rules.hpp"
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

namespace {

// [문법] class 상속: Python class StatePublisher(Node): 에 해당한다.
class StatePublisher : public rclcpp::Node
{
public:
  StatePublisher()
  : Node("state_pub", "/ch13"), published_(false)
  {
    // Python QoSProfile(reliability=RELIABILITY[STATE_RELIABILITY],
    // durability=DURABILITY[STATE_DURABILITY], history=KEEP_LAST,
    // depth=STATE_DEPTH) 대응. Durability가 Transient Local인 것이
    // 이 실습의 핵심: 발행이 끝난 뒤 접속한 구독자도 보관본을 받는다.
    rclcpp::QoS qos(rclcpp::KeepLast(ch13_state::kStateDepth));
    qos.reliability(
      ch13_state::reliability_policy(ch13_state::kStateReliability));
    qos.durability(
      ch13_state::durability_policy(ch13_state::kStateDurability));
    publisher_ = create_publisher<std_msgs::msg::String>("map_state", qos);
    // 디스커버리가 끝나기 전에 발행해도 Transient Local이 보관해 준다.
    // 타이머는 계속 돌지만 publish_once의 published_ 가드가 한 번만
    // 발행하게 막는다(Python판과 같은 구조).
    // [문법] 람다 [this]() { ... }는 Python 콜백(self.publish_once)처럼
    // 나중에 호출될 익명 함수다. [this] 캡처로 멤버에 접근한다.
    timer_ = create_wall_timer(
      std::chrono::duration<double>(0.5),
      [this]() { publish_once(); });
  }

private:
  void publish_once()
  {
    if (published_) {
      return;
    }
    published_ = true;
    std_msgs::msg::String msg;
    // [문법] std::string(kMapStateText)는 string_view를 소유 문자열로
    // 복사한다. 메시지 필드는 값을 소유해야 하므로 변환이 필요하다.
    msg.data = std::string(ch13_state::kMapStateText);
    publisher_->publish(msg);
    std::cout << "TX " << msg.data << std::endl;
    std::cout << "Holding state for late subscribers. Ctrl+C to stop."
              << std::endl;
  }

  bool published_;
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr publisher_;
  rclcpp::TimerBase::SharedPtr timer_;
};

}  // namespace

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<StatePublisher>();
  std::cout << "Ready /ch13/map_state durability="
            << ch13_state::kStateDurability
            << " depth=" << ch13_state::kStateDepth << std::endl;
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}
