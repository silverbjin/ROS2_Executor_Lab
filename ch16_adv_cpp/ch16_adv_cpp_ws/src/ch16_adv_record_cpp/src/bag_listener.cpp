// =====================================================================
// CH16 심화 C++판 — bag_listener.cpp (bag 재생 수신 카운터 LAB-A2)
// Python 원본: docs/ch16/ADV/R01/ch16_adv_ws/src/ch16_adv_record/ch16_adv_record/bag_listener.py
// 수신할 때마다 누적 건수를 출력한다.
// =====================================================================
#include <cstdio>
#include <memory>

#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

class BagListener : public rclcpp::Node {
 public:
  BagListener() : Node("bag_listener"), count_(0) {
    sub_ = create_subscription<std_msgs::msg::String>(
        "signal", 10,
        [this](const std_msgs::msg::String& msg) { on_msg(msg); });
    std::printf("READY bag_listener\n");
    std::fflush(stdout);
  }

  ~BagListener() override {
    std::printf("DONE bag_listener count=%d\n", count_);
    std::fflush(stdout);
  }

 private:
  void on_msg(const std_msgs::msg::String& msg) {
    ++count_;
    std::printf("RECEIVED count=%d %s\n", count_, msg.data.c_str());
    std::fflush(stdout);
  }

  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr sub_;
  int count_;
};

int main(int argc, char* argv[]) {
  rclcpp::init(argc, argv);
  auto node = std::make_shared<BagListener>();
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}
