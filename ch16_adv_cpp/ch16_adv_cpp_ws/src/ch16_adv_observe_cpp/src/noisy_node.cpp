// =====================================================================
// CH16 심화 C++판 — noisy_node.cpp (로그 정책 LAB-A4)
// Python 원본: docs/ch16/ADV/R01/ch16_adv_ws/src/ch16_adv_observe/ch16_adv_observe/noisy_node.py
// throttle 유무에 따른 정보 로그량 비교 + ERROR 누락 확인.
// [비교] rclcpp 로그 매크로는 throttle을 매크로 이름으로 구분한다:
// RCLCPP_INFO_THROTTLE(logger, clock, 주기ms, ...).
// Python get_logger().info(..., throttle_duration_sec=...) 대응.
// =====================================================================
#include <chrono>
#include <cstdio>
#include <memory>

#include "rclcpp/rclcpp.hpp"

class NoisyNode : public rclcpp::Node {
 public:
  NoisyNode() : Node("noisy_node"), count_(0) {
    declare_parameter("throttle_sec", 0.0);
    throttle_ = get_parameter("throttle_sec").as_double();
    timer_ = create_wall_timer(std::chrono::milliseconds(50),
                               [this]() { tick(); });
    RCLCPP_ERROR(get_logger(), "injected error event");
    std::printf("READY noisy_node\n");
    std::fflush(stdout);
  }

  ~NoisyNode() override {
    std::printf("DONE noisy_node count=%d\n", count_);
    std::fflush(stdout);
  }

 private:
  void tick() {
    ++count_;
    if (throttle_ > 0.0) {
      // [문법] 매크로 인자는 쉼표로 구분되며, 주기는 밀리초 정수다.
      RCLCPP_INFO_THROTTLE(get_logger(), *get_clock(),
                           static_cast<int>(throttle_ * 1000),
                           "tick %d", count_);
    } else {
      RCLCPP_INFO(get_logger(), "tick %d", count_);
    }
  }

  rclcpp::TimerBase::SharedPtr timer_;
  int count_;
  double throttle_;
};

int main(int argc, char* argv[]) {
  rclcpp::init(argc, argv);
  auto node = std::make_shared<NoisyNode>();
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}
