// =====================================================================
// CH16 심화 C++판 — signal_source.cpp (합성 신호원, LAB-A8 지연 주입)
// Python 원본: docs/ch16/ADV/R01/ch16_adv_ws/src/ch16_adv_observe/ch16_adv_observe/signal_source.py
// /ch16_adv/signal 10Hz. delay_every로 주기 지연을 주입한다.
// =====================================================================
#include <chrono>
#include <cstdio>
#include <memory>
#include <string>
#include <thread>  // std::this_thread::sleep_for (Python time.sleep)

#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

class SignalSource : public rclcpp::Node {
 public:
  SignalSource() : Node("signal_source"), count_(0) {
    declare_parameter("rate_hz", 10.0);
    declare_parameter("delay_every", 0);
    declare_parameter("delay_sec", 0.5);
    const double rate = get_parameter("rate_hz").as_double();
    delay_every_ = static_cast<int>(get_parameter("delay_every").as_int());
    delay_sec_ = get_parameter("delay_sec").as_double();
    pub_ = create_publisher<std_msgs::msg::String>("signal", 10);
    timer_ = create_wall_timer(std::chrono::duration<double>(1.0 / rate),
                               [this]() { tick(); });
    std::printf("READY signal_source\n");
    std::fflush(stdout);
  }

  ~SignalSource() override {
    std::printf("DONE signal_source count=%d\n", count_);
    std::fflush(stdout);
  }

 private:
  void tick() {
    ++count_;
    // [문법] %는 나머지 연산자. Python %와 같다.
    if (delay_every_ != 0 && count_ % delay_every_ == 0) {
      std::this_thread::sleep_for(
          std::chrono::duration<double>(delay_sec_));
    }
    std_msgs::msg::String msg;
    msg.data = "signal=" + std::to_string(count_);
    pub_->publish(msg);
  }

  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  int count_;
  int delay_every_;
  double delay_sec_;
};

int main(int argc, char* argv[]) {
  rclcpp::init(argc, argv);
  auto node = std::make_shared<SignalSource>();
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}
