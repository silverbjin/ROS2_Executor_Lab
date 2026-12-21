// Python 원본: docs/ch15/P04/R01/ch15_ws/src/ch15_basic/ch15_basic/listener.py
// 대응 관계: Listener(Node) -> Listener : public rclcpp::Node, cb() -> cb().
// 출력 계약(READY/RECEIVED), 파라미터(topic)는 동일하다.
// [문법] rclcpp 헤더: Python의 import rclpy / from rclpy.node import Node에 대응.
#include <rclcpp/rclcpp.hpp>
#include <std_msgs/msg/string.hpp>
#include <cstdio>
#include <string>

namespace
{
class Listener : public rclcpp::Node
{
public:
  Listener()
  : Node("listener")
  {
    const std::string topic =
      declare_parameter<std::string>("topic", "chatter");
    // create_subscription<타입>(토픽, 큐, 콜백): Python
    // create_subscription(String, topic, self.cb, 10)과 인자 순서만 다르다.
    // [문법] std::bind(&Listener::cb, this, std::placeholders::_1):
    //        멤버 함수를 콜백으로 묶는다. Python 바운드 메서드 self.cb에 대응.
    //        _1은 "호출 때 첫 인자(메시지)를 여기에 넣어라"는 자리 표시다.
    sub_ = create_subscription<std_msgs::msg::String>(
      topic, 10,
      std::bind(&Listener::cb, this, std::placeholders::_1));
    std::printf("READY node=listener topic=%s\n", topic.c_str());
    std::fflush(stdout);
  }

private:
  // [문법] ConstSharedPtr 인자: 메시지를 복사 없이 읽기 전용으로 받는다.
  //        Python cb(self, msg)의 msg 참조 전달과 같은 의도이며,
  //        const라서 콜백 안에서 메시지를 바꿀 수 없다.
  void cb(const std_msgs::msg::String::ConstSharedPtr msg)
  {
    std::printf("RECEIVED data=%s\n", msg->data.c_str());
    std::fflush(stdout);
  }

  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr sub_;
};
}  // namespace

int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<Listener>();
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}
