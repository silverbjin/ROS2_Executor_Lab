// =====================================================================
// CH16 본편 C++판 — listener.cpp (D-01/D-03 수신 카운터)
// Python 원본: docs/ch16/P04/R01/ch16_ws/src/ch16_basic/ch16_basic/listener.py
// 토픽 "signal", 출력 계약 READY/RECEIVED/DONE 동일.
// =====================================================================
#include <cstdio>
#include <memory>

#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

class Listener : public rclcpp::Node {
 public:
  Listener() : Node("listener"), count_(0) {
    // [문법] create_subscription<타입>(토픽, 큐, 콜백).
    // 콜백 람다의 인자 타입은 const std_msgs::msg::String& —
    // 메시지 복사 없이 참조로 받는다. Python on_msg(self, msg) 대응.
    // 람다를 멤버 변수(sub_)에 보관해야 구독이 유지된다. Python에서
    // self.sub에 보관한 것과 같은 이유다(보관하지 않으면 해제된다).
    sub_ = create_subscription<std_msgs::msg::String>(
        "signal", 10,
        [this](const std_msgs::msg::String& msg) { on_msg(msg); });
    std::printf("READY node=listener\n");
    std::fflush(stdout);
  }

  ~Listener() override {
    std::printf("DONE node=listener received=%d\n", count_);
    std::fflush(stdout);
  }

 private:
  void on_msg(const std_msgs::msg::String& msg) {
    ++count_;
    // [문법] printf 형식 지정자 %s는 C 문자열(const char*)을 받는다.
    // std::string은 .c_str()로 변환한다. Python f-string 대응.
    std::printf("RECEIVED data=%s\n", msg.data.c_str());
    std::fflush(stdout);
    RCLCPP_DEBUG(get_logger(), "received %s count=%d", msg.data.c_str(),
                 count_);
  }

  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr sub_;
  int count_;
};

int main(int argc, char* argv[]) {
  rclcpp::init(argc, argv);
  auto node = std::make_shared<Listener>();
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}
